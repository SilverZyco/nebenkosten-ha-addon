# Nebenkosten Portal – Home Assistant Add-on

Nebenkostenabrechnung, Mieterportal und Vertragsverwaltung für kleine Mehrfamilienhäuser –
komplett selbst gehostet auf dem eigenen Home Assistant. Keine Cloud, kein Abo, die Daten
bleiben im Haus.

![Logo](nebenkosten/icon.png)

## Was es kann

**Für Vermieter**

- **Jahresabrechnung auf Knopfdruck** – Wasser, Gas/Wärme, Müll, Grundsteuer, Versicherung,
  Allgemeinstrom, Wartung; tagesgenaue Aufteilung bei Mieterwechsel, PDF je Wohnung
- **Belege per KI einlesen** – Rechnung hochladen, OCR + KI ziehen Beträge, Zeiträume und
  Verbräuche heraus; gerechnet wird ausschließlich deterministisch im Backend
- **Zählerstände per Foto** – Zähler fotografieren, Stand und Zählernummer werden erkannt
- **Mietverträge, Mieterhöhungen, Hausunterlagen** – erstellen, versenden und digital
  unterschreiben lassen
- **Quittungen, Schlüsselverwaltung, Bedienungsanleitungen**
- **Backup & Restore** direkt in der Oberfläche

**Für Mieter**

- Eigener Login mit Abrechnungen, Belegen, Verträgen und Anleitungen
- Dokumente online lesen und unterschreiben

## Installation

1. In Home Assistant: **Einstellungen → Add-ons → Add-on Store → ⋮ → Repositories**
2. Diese Adresse hinzufügen: `https://github.com/SilverZyco/nebenkosten-ha-addon`
3. **Nebenkosten Portal** installieren und starten
   (der erste Build dauert einige Minuten, das Image wird lokal gebaut)
4. Im **Protokoll** des Add-ons steht das einmalige Admin-Passwort
5. Portal öffnen: `http://<home-assistant>:8099`

Details zu Einrichtung, Optionen, Backup und Sicherheit: [nebenkosten/DOCS.md](nebenkosten/DOCS.md)

## Stand des Projekts

Das Portal ist im Echtbetrieb für ein Haus mit vier Einheiten entstanden. Einige Dinge sind
deshalb noch fest auf dieses Haus zugeschnitten:

- Verteilerschlüssel für die Wohnungen `EG`, `OG`, `DG` und eine Eigentümereinheit `DU`
- Müllabrechnung im Format des EVS (Saarland)
- Wärmeabrechnung über Wärmemengenzähler je Wohnung
- Texte der Vertragsvorlagen

Für andere Häuser muss der Code aktuell angepasst werden. Frei konfigurierbare Wohnungen und
Verteilerschlüssel sind der nächste große Schritt.

## Technik

| Teil | Technik |
| --- | --- |
| Backend | FastAPI, SQLAlchemy, Alembic, PostgreSQL 16 |
| Frontend | Next.js 14, React, Tailwind |
| PDF / OCR | ReportLab, Tesseract |
| KI (optional) | OpenAI API |
| Container | ein Image mit nginx, supervisord, PostgreSQL |

Architekturen: `amd64`, `aarch64`

## Entwicklung

```bash
cd nebenkosten/backend
pip install -r requirements.txt pytest
pytest
```

Die Tests decken die Abrechnungslogik ab (Wasser, Gas, Fixkosten, Zeitanteile) und laufen
ohne Datenbank.

## Hinweis

Das Portal ersetzt keine Rechtsberatung. Abrechnungen und Vertragsvorlagen vor dem Versand
prüfen – insbesondere die Vorgaben der Heizkostenverordnung und des
Kohlendioxidkostenaufteilungsgesetzes.
