# RTL9210 Studio

Eigenständiges Programm mit deutscher Oberfläche für Gehäuse mit den Realtek-Chips RTL9210, RTL9210B, RTL9210C(N) und RTL9220. Sie arbeitet mit Firmware, Konfigurationen und Dumps aus dem Repo [bensuperpc/rtl9210](https://github.com/bensuperpc/rtl9210).

Das Programm öffnet ein eigenes Fenster, keinen Browser. Die Oberfläche läuft darin über einen internen Server, der nur auf 127.0.0.1 hört. Als installiertes Programm braucht es nichts weiter (die Fensterkomponente WebView2 richtet der Installer bei Bedarf ein). Ohne WebView2 öffnet es die Oberfläche ersatzweise im Browser.

## Was das Programm kann

| Seite | Funktion |
| --- | --- |
| Übersicht | Realtek-Gehäuse finden (Chip, VID:PID, Seriennummer), Sicherheitscheck, Hinweis auf Updates |
| Firmware | Firmware-Liste aus dem Repo mit Warnungen (1.32.87 instabil, unter 1.33.44 zu alt), Vorbereiten: Download, sicheres Entpacken, cfg ablegen, SERIAL aus Dump, DISK_IPS_THRES auskommentieren, Werkzeug-INI vorbelegen, Realtek-Werkzeug starten |
| Konfiguration | .cfg laden, alle rund 50 Variablen mit deutscher Erklärung bearbeiten, Low-Power-Profil, Werte prüfen, speichern |
| Sicherung | Dump des Realtek-Werkzeugs importieren, in eine .cfg umwandeln (wie `tools/dump2cfg.py` im Repo), eigene Dateien verwalten |
| Unbrick | Geführte Checkliste zur Rettung über den SPI-Flash-Chip |
| Linux TRIM | udev-Regel erzeugen und anlegen, TRIM mit `lsblk -D` prüfen |
| Treiber | Status der USB-Treiber von Windows, Gerät neu starten, Hardware neu einlesen |
| Updates | Auto-Updater für neue GitHub-Releases, Hinweis auf Neuerungen im Firmware-Repo |
| Anleitung | Diese Anleitung und die README des Repos komplett auf Deutsch |

## Was das Programm nicht kann

- Es flasht nicht selbst. Das Realtek-Werkzeug UTHSB_MPtool ist ein fremdes Windows-Programm ohne Kommandozeile. Das Studio bereitet alles vor und startet es, den Flash-Knopf drückst du dort.
- Das Werkzeug selbst bleibt in seiner Originalsprache und lässt sich nicht übersetzen.
- Es liest die Firmware-Version des Chips nicht aus.

## Alles drin: Firmware-Bibliothek

Der vollständige Installer `RTL9210Studio-Setup-x.y.z.exe` (rund 600 MB) enthält eine Kopie von `firmware`, `configure`, `dump` und `tools` aus bensuperpc/rtl9210. Damit laufen Firmware-Auswahl, Konfigurationen und Vorlagen komplett offline. `library/QUELLE.txt` nennt den Stand. Die Dateien stammen von station-drivers.com, Realtek und anderen, das Quell-Repo nennt keine Lizenz. Prüfe vor dem Weitergeben deines Releases, ob du das darfst.

Der Auto-Updater lädt die schlanke Datei `RTL9210Studio-Update-x.y.z.exe` ohne Bibliothek. Die Bibliothek bleibt dabei erhalten.

## Starten ohne Installation

`Start.bat` doppelklicken (Windows) oder `python app/main.py` (Python 3.9+ und `pip install pywebview`). Mit `--browser` zeigt es die Oberfläche im Browser statt im eigenen Fenster, mit `--no-browser` startet nur der Server, mit `--check-update` prüft es nur auf Updates, mit `--selftest DATEI` prüft es sich selbst.

## Installer und Auto-Updater einrichten

1. Lege auf GitHub ein neues Repo an (zum Beispiel `Butchies/rtl9210-Studio`) und lade den Inhalt dieses Ordners hoch.
2. Trage in `app/version.py` bei `APP_REPO` dein Repo ein. Das ist optional, du kannst es auch später im Programm auf der Seite Updates eintragen.
3. Ein Release erzeugst du mit einem Tag:
   ```
   git tag v1.2.0
   git push origin v1.2.0
   ```
4. Der Workflow `.github/workflows/release.yml` läuft dann auf GitHub, baut das Programm mit PyInstaller und den Installer mit Inno Setup und veröffentlicht `RTL9210Studio-Setup-1.2.0.exe` (voll) und `RTL9210Studio-Update-1.2.0.exe` (schlank), jeweils mit `.sha256`-Datei, als Release.
5. Installierte Programme sehen das neue Release beim Start und alle 6 Stunden, zeigen ein Banner und installieren es auf Knopfdruck. Die Prüfsumme wird vorher verglichen.

Lokal bauen geht mit `Bauen.bat`, dafür brauchst du Python, PyInstaller und [Inno Setup 6](https://jrsoftware.org/isinfo.php).

Der Installer ist deutsch, legt Startmenü und optional Desktop-Symbol und Autostart an und kann mit Administratorrechten die USB-Geräte neu einlesen.

## Aufbau

```
app/main.py        Start, Programmfenster (pywebview), Selbsttest
app/server.py      lokaler Webserver und API
app/core.py        Funktionen (Geräte, Firmware, cfg, Dumps, Updates)
app/de.py          deutsche cfg-Beschreibungen und Kommentar-Übersetzung
app/web/           Oberfläche (index.html, app.js)
app/docs/          Anleitung und deutsche Repo-README
app/data/index.json  Offline-Liste der Repo-Dateien (neu erzeugen: tools/make_index.py)
installer/         Inno-Setup-Skript
.github/workflows/ Release-Bau
tests_core.py      Selbsttests
```

## Sicherheit

- Der Server hört nur auf 127.0.0.1. Anfragen mit fremdem Host-Namen werden abgelehnt.
- Alle ändernden Aufrufe brauchen ein Token, das nur die ausgelieferte Seite kennt. Andere Webseiten im Browser können das Programm nicht fernsteuern.
- Archive werden gegen Pfad-Tricks (Zip Slip) geprüft. Das Werkzeug wird nur aus dem eigenen Arbeitsordner gestartet.
- Updates kommen nur von GitHub-Servern und werden mit der `.sha256`-Datei geprüft.
- Das Flashen bleibt auf eigenes Risiko. Das Programm verlangt vorher die Bestätigung, dass gesichert wurde.

Das Repo bensuperpc/rtl9210 steht unter keiner genannten Lizenz. Dieses Programm gehört nicht zu dessen Autor oder zu Realtek.
