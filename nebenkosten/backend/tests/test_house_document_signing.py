"""Mieter dürfen beim Unterschreiben nur Ankreuzfelder ändern, nie den Text."""
from app.api.tenant.house_documents import _only_checkboxes_changed

ORIGINAL = "Übergabeprotokoll\n[ ] Schlüssel erhalten\n[x] Zähler abgelesen\nMiete: 500 EUR"


def test_ticking_checkboxes_is_allowed():
    assert _only_checkboxes_changed(ORIGINAL, ORIGINAL.replace("[ ]", "[x]"))
    assert _only_checkboxes_changed(ORIGINAL, ORIGINAL.replace("[x]", "[ ]"))
    assert _only_checkboxes_changed(ORIGINAL, ORIGINAL)


def test_windows_line_endings_are_tolerated():
    assert _only_checkboxes_changed(ORIGINAL, ORIGINAL.replace("\n", "\r\n"))


def test_changing_the_text_is_rejected():
    assert not _only_checkboxes_changed(ORIGINAL, ORIGINAL.replace("500 EUR", "5 EUR"))
    assert not _only_checkboxes_changed(ORIGINAL, ORIGINAL + "\nZusatz")
    assert not _only_checkboxes_changed(ORIGINAL, "[x]")
