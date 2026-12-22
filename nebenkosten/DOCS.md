# Nebenkosten Portal

Nebenkostenabrechnung, Mieterportal und Vertragsverwaltung für kleine Mehrfamilienhäuser.

## Erster Start

1. Add-on starten. Der erste Start dauert etwas länger (Datenbank wird angelegt).
2. Reiter **Protokoll** öffnen. Dort steht einmalig:

   ```
   ✓ Admin-Zugang angelegt: admin@nebenkosten.de
     Einmal-Passwort: ……………
   ```

3. `http://<home-assistant>:8099` öffnen und anmelden.
4. Unter **Profil** sofort E-Mail und Passwort ändern.
5. Unter **Wohnungen** Hausdaten, Bankverbindung und Zählernummern pflegen.

Das Passwort wird nur beim allerersten Start angezeigt. Verpasst? Siehe
[Admin-Zugang zurücksetzen](#admin-zugang-zurücksetzen).

## Typischer Ablauf einer Jahresabrechnung

1. **Zählerstände** zum Jahresanfang und Jahresende erfassen (Eingabe oder Foto)
2. **Dokumente** – Rechnungen und Bescheide des Jahres hochladen
3. **KI-Inbox** – erkannte Werte prüfen und bestätigen
4. **Abrechnungen** – Jahr berechnen, Warnungen prüfen, PDFs erzeugen
5. Abrechnung für die Mieter **freigeben** – sie erscheint im Mieterportal

## Mieterzugänge

Mieter werden unter **Mietverhältnisse** angelegt und melden sich an derselben Adresse an.
Sie sehen nur ihre eigenen freigegebenen Abrechnungen, Verträge und Dokumente.

## Optionen

| Option | Bedeutung |
| --- | --- |
| `postgres_password` | Passwort der internen Datenbank. Vor dem ersten Start setzen, danach nicht mehr ändern. |
| `secret_key` | Schlüssel für Anmelde-Sitzungen. `auto` erzeugt einen zufälligen Schlüssel. |
| `openai_api_key` | Optional, für Belegerkennung und Zählerfotos. `none` = aus. |
| `openai_model` | Verwendetes Modell, Standard `gpt-4o`. |
| `ocr_enabled` | Lokale Texterkennung für hochgeladene Belege. |
| `ai_enabled` | KI-Auswertung der Belege über OpenAI. |
| `restore_from` | Pfad zu einer SQL-Sicherung, die in eine **leere** Datenbank eingespielt wird. |
| `force_restore` | Überschreibt die vorhandene Datenbank mit der Sicherung. Danach wieder ausschalten. |
| `reset_admin_email` / `reset_admin_password` | Setzt den ersten Administrator neu. Danach wieder auf `none`. |

## Datenschutz und KI

- Alle Daten liegen lokal im Add-on (`/data`).
- Ist die KI-Auswertung aktiv, werden der erkannte Text bzw. das Bild eines Belegs oder
  Zählerfotos an OpenAI übertragen. Gerechnet wird immer lokal.
- Mit `ai_enabled: false` oder `openai_api_key: none` verlässt nichts das Heimnetz.

## Sicherheit

- Das Portal läuft unverschlüsselt auf Port 8099 und ist für das **Heimnetz** gedacht.
- Den Port **nicht** direkt ins Internet freigeben. Für den Zugriff von außen einen
  HTTPS-Reverse-Proxy (z. B. Nginx Proxy Manager, Cloudflare Tunnel) oder ein VPN nutzen.
- Installationen bis Version 1.3.7 wurden mit einem festen Standardpasswort angelegt.
  Solange es noch aktiv ist, erscheint bei jedem Start eine Warnung im Protokoll –
  bitte unter **Profil** ändern.

## Backup

- **Home-Assistant-Backup:** Das Add-on wird während der Sicherung kurz angehalten, damit
  die Datenbank konsistent gesichert wird. Das Portal ist in dieser Zeit nicht erreichbar.
- **Im Portal:** Unter **Einstellungen → Backup** lässt sich jederzeit ein Archiv mit
  Datenbank und allen Dateien herunterladen und wieder einspielen.

## Admin-Zugang zurücksetzen

1. In den Add-on-Optionen `reset_admin_email` und `reset_admin_password` setzen
2. Add-on neu starten – im Protokoll erscheint die Bestätigung
3. Beide Optionen wieder auf `none` stellen, sonst wird das Passwort bei jedem Start
   erneut gesetzt

## Eigene Vorlagen

Dateien aus `/share/nebenkosten-dokumente` werden beim Start als Vorlagen für die
Hausunterlagen übernommen.
