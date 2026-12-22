# Changelog

## 1.3.8

### Sicherheit

- **Kein festes Standardpasswort mehr.** Neue Installationen erhalten ein zufälliges
  Einmal-Passwort, das beim ersten Start im Protokoll steht. Bestehende Installationen
  werden im Protokoll gewarnt, solange das alte Standardpasswort noch aktiv ist.
- Quittungen: Mieter konnten Quittungen anderer Mieter abrufen, sobald deren Abrechnung
  freigegeben war. Jetzt nur noch die eigene.
- Zählerfotos sind nur noch für angemeldete Administratoren abrufbar.
- Hausunterlagen: Beim Unterschreiben können Mieter nur noch Ankreuzfelder ändern, nicht
  mehr den Dokumenttext.
- Fremde Webseiten dürfen die API nicht mehr ansprechen (CORS abgeschaltet).
- Passwörter und API-Key werden in der Add-on-Konfiguration verdeckt angezeigt.
- Restore entpackt das Datei-Archiv abgesichert gegen Pfad-Manipulation.

### Behoben

- `restore_from` hat die Sicherung bei **jedem** Start erneut über die vorhandene
  Datenbank eingespielt. Die Prüfung „nur in leere Datenbank“ greift jetzt wirklich.
- Admin-Reset wurde stillschweigend übersprungen, sobald es mehr als einen Administrator gab.
- Admin-Reset funktioniert jetzt auch mit Anführungszeichen im Passwort.

### Neu

- Home-Assistant-Backups sichern die Datenbank konsistent (Add-on wird dafür kurz angehalten).
- Dokumentation, Changelog, Icon und Beschreibungen der Optionen (Deutsch/Englisch) im Add-on.
- Automatische Tests für die Abrechnungslogik.

## 1.3.7

- Ingress rückgängig gemacht (Next.js nicht kompatibel mit dem HA-Ingress-Proxy)

## 1.3.4 – 1.3.5

- Upload von Bedienungsanleitungen korrigiert
- Migration 018 korrigiert

## 1.3.0 – 1.3.3

- Bedienungsanleitungen für Mieter
- Foto zum Zählerstand
- Restore führt Migrationen aus und ignoriert harmlose Fehler

## 1.2.x

- Admin-Passwort-Reset über die Add-on-Konfiguration
- Diverse Korrekturen an Restore und Login
