"""Tests für die deterministische Abrechnungslogik (ohne Datenbank)."""
from datetime import date
from decimal import Decimal

from app.services.calculation_fixed import FixedCostAllocation
from app.services.calculation_gas import GasHeatCalculation
from app.services.calculation_utils import (
    _round2,
    days_in_period,
    days_in_year,
    prorate,
    prorate_by_period,
)
from app.services.calculation_water import WaterCalculation

D = Decimal


def full_year(year: int) -> dict:
    return {"tenancy_start": date(year, 1, 1), "tenancy_end": date(year, 12, 31)}


# ── Hilfsfunktionen ──────────────────────────────────────────────────────────

def test_round2_rounds_half_up():
    assert _round2(D("1.005")) == D("1.01")
    assert _round2(D("2.674")) == D("2.67")


def test_days_in_year_handles_leap_years():
    assert days_in_year(2024) == 366
    assert days_in_year(2025) == 365
    assert days_in_year(2100) == 365
    assert days_in_year(2000) == 366


def test_days_in_period_is_clamped_to_year_and_inclusive():
    assert days_in_period(date(2023, 6, 1), date(2026, 1, 31), 2025) == 365
    assert days_in_period(date(2025, 7, 1), date(2025, 7, 1), 2025) == 1
    assert days_in_period(date(2026, 1, 1), date(2026, 3, 1), 2025) == 0


def test_prorate_by_share_and_days():
    # 1 von 5 Anteilen, halbes Schaltjahr
    assert prorate(D("1000"), 183, 366, 1, 5) == D("100.00")
    assert prorate(D("1000"), 10, 0) == D("0.00")


def test_prorate_by_period_splits_invoice_across_years():
    # Rechnung 28.11.2024–31.05.2025 = 185 Tage, davon 34 in 2024 und 151 in 2025
    total = D("185.00")
    assert prorate_by_period(total, date(2024, 11, 28), date(2025, 5, 31), 2024) == D("34.00")
    assert prorate_by_period(total, date(2024, 11, 28), date(2025, 5, 31), 2025) == D("151.00")
    assert prorate_by_period(total, date(2024, 11, 28), date(2025, 5, 31), 2026) == D("0.00")


# ── Wasser ───────────────────────────────────────────────────────────────────

def test_water_distributes_full_invoice_by_consumption():
    calc = WaterCalculation(total_cost=D("600.00"), main_m3=D("120"))
    res = calc.calculate({
        "EG": {"apartment_m3": D("40"), "washer_m3": D("10"), "has_washer": True},
        "OG": {"apartment_m3": D("30"), "washer_m3": None, "has_washer": False},
        "DG": {"apartment_m3": D("40"), "washer_m3": D("5"), "has_washer": False},
    })
    # Hauptzähler 120 m³ / Unterzähler 120 m³ → Faktor 1, 5 €/m³
    assert res["EG"]["cost"] == D("250.00")
    assert res["OG"]["cost"] == D("150.00")
    assert res["DG"]["cost"] == D("200.00")  # Waschzähler zählt nur mit has_washer
    assert sum(r["cost"] for r in res.values()) == D("600.00")
    assert calc.warnings == []


def test_water_rounding_never_loses_a_cent():
    calc = WaterCalculation(total_cost=D("100.00"), main_m3=D("30"))
    res = calc.calculate({
        code: {"apartment_m3": D("10"), "washer_m3": None, "has_washer": False}
        for code in ("EG", "OG", "DG")
    })
    assert sum(r["cost"] for r in res.values()) == D("100.00")


def test_water_warns_when_correction_factor_out_of_tolerance():
    calc = WaterCalculation(total_cost=D("300.00"), main_m3=D("150"))
    calc.calculate({
        "EG": {"apartment_m3": D("50"), "washer_m3": None, "has_washer": False},
        "OG": {"apartment_m3": D("50"), "washer_m3": None, "has_washer": False},
    })
    assert any("Korrekturfaktor" in w for w in calc.warnings)


def test_water_negative_reading_is_clamped_and_reported():
    calc = WaterCalculation(total_cost=D("100.00"), main_m3=D("10"))
    res = calc.calculate({
        "EG": {"apartment_m3": D("-3"), "washer_m3": None, "has_washer": False},
        "OG": {"apartment_m3": D("10"), "washer_m3": None, "has_washer": False},
    })
    assert res["EG"]["cost"] == D("0.00")
    assert res["OG"]["cost"] == D("100.00")
    assert any("Rückläufiger Zähler bei EG" in w for w in calc.warnings)


def test_water_without_consumption_allocates_nothing():
    calc = WaterCalculation(total_cost=D("100.00"), main_m3=D("10"))
    res = calc.calculate({"EG": {"apartment_m3": D("0"), "washer_m3": None, "has_washer": False}})
    assert res["EG"]["cost"] == D("0")
    assert calc.warnings


# ── Gas / Wärme ──────────────────────────────────────────────────────────────

def test_gas_distributes_by_heat_meter_share():
    calc = GasHeatCalculation(total_cost=D("2000.00"), bill_total_kwh=D("20000"))
    res = calc.calculate({
        "EG": {"mwh_start": D("10.000"), "mwh_end": D("20.000")},  # 10.000 kWh
        "OG": {"mwh_start": D("5.000"), "mwh_end": D("11.000")},   # 6.000 kWh
        "DG": {"mwh_start": D("0.000"), "mwh_end": D("4.000")},    # 4.000 kWh
    })
    assert res["EG"]["cost"] == D("1000.00")
    assert res["OG"]["cost"] == D("600.00")
    assert res["DG"]["cost"] == D("400.00")
    assert calc.warnings == []


def test_gas_costs_always_sum_to_invoice():
    calc = GasHeatCalculation(total_cost=D("1000.00"), bill_total_kwh=D("9500"))
    res = calc.calculate({
        code: {"mwh_start": D("0"), "mwh_end": D("3.333")} for code in ("EG", "OG", "DG")
    })
    assert sum(r["cost"] for r in res.values()) == D("1000.00")


def test_gas_warns_when_meters_and_invoice_diverge():
    calc = GasHeatCalculation(total_cost=D("1000.00"), bill_total_kwh=D("20000"))
    calc.calculate({"EG": {"mwh_start": D("0"), "mwh_end": D("10")}})
    assert any("Korrekturfaktor" in w for w in calc.warnings)


# ── Fixkosten ────────────────────────────────────────────────────────────────

def test_property_tax_gives_owner_unit_two_of_five_shares():
    occupancy = {code: full_year(2025) for code in ("EG", "OG", "DG", "DU")}
    res = FixedCostAllocation().allocate("property_tax", D("1000.00"), occupancy, 2025)
    assert res == {"EG": D("200.00"), "OG": D("200.00"), "DG": D("200.00"), "DU": D("400.00")}


def test_insurance_excludes_owner_unit():
    occupancy = {code: full_year(2025) for code in ("EG", "OG", "DG", "DU")}
    res = FixedCostAllocation().allocate("insurance", D("900.00"), occupancy, 2025)
    assert res["DU"] == D("0.00")
    assert res["EG"] == res["OG"] == res["DG"] == D("300.00")


def test_fixed_costs_are_prorated_for_partial_year_tenancy():
    occupancy = {code: full_year(2025) for code in ("EG", "OG", "DG", "DU")}
    occupancy["OG"] = {"tenancy_start": date(2025, 7, 1), "tenancy_end": date(2025, 12, 31)}
    res = FixedCostAllocation().allocate("rainwater", D("1460.00"), occupancy, 2025)
    assert res["EG"] == D("365.00")
    assert res["OG"] == D("184.00")  # 184 von 365 Tagen
