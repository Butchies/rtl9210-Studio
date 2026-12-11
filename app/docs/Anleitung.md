# Anleitung zu RTL9210 Studio

RTL9210 Studio hilft dir bei Gehäusen mit den Realtek-Chips RTL9210, RTL9210B, RTL9210C(N) und RTL9220. Es bereitet Firmware und Konfigurationen vor, sichert deine Einstellungen und führt dich durch die Rettung eines defekten Gehäuses. Das Programm hat ein eigenes Fenster, ein Browser wird nicht gebraucht. Intern läuft ein Server nur auf deinem Rechner (127.0.0.1).

**Wichtig:** Das eigentliche Flashen macht das Realtek-Werkzeug UTHSB_MPtool. Es ist ein fremdes Windows-Programm und lässt sich nicht automatisch bedienen. RTL9210 Studio bereitet alles vor und startet es, den Flash-Knopf drückst du selbst. Flashen kann ein Gehäuse unbrauchbar machen. Alles geschieht auf eigenes Risiko.

## 1. Installation

1. `RTL9210Studio-Setup-x.y.z.exe` starten und den Schritten folgen. Sie enthält alles Nötige, auch die Firmware-Bibliothek, und läuft ohne Internet.
2. Im Installer lassen sich Desktop-Symbol, Autostart und der automatische Update-Check wählen.
3. Nach der Installation öffnet sich das Programmfenster. Der Installer richtet dafür bei Bedarf die Microsoft-Komponente WebView2 ein.
4. Wenn du das Fenster schließt, beendet sich das Programm. Der Knopf **Beenden** oben rechts macht dasselbe.
5. Sollte WebView2 fehlen, öffnet sich die Oberfläche ersatzweise im Browser.

Ohne Installation: Python 3.9 oder neuer installieren und `Start.bat` ausführen (installiert pywebview selbst).

## Design

Oben rechts im Kopfband wählst du mit den Farbpunkten eines von 7 Designs: Ozean (Standard), Neon Lila, Sunset, Smaragd, Gold Lounge, Mitternacht und Hell (Blau-Weiß). Die Wahl wird gespeichert. Beim Start läuft eine kurze Willkommensanimation (ein Klick überspringt sie), beim Beenden erscheint ein Abschied.

## 2. Übersicht

- **Gerät suchen** zeigt angeschlossene Realtek-Gehäuse mit Chip, Name, VID:PID und Seriennummer. Die Firmware-Version liest das Realtek-Werkzeug aus, das Programm kann sie nicht lesen.
- Der **Sicherheitscheck** erinnert dich an die Sicherung und daran, das Laufwerk vor dem Flashen zu entfernen.
- Ein gelbes Banner meldet neue Programm-Versionen und Änderungen im Firmware-Repo.

## 3. Sicherung

Mache das immer zuerst.

1. Gehäuse anschließen und UTHSB_MPtool starten (es steckt in jedem Firmware-Archiv, siehe Firmware).
2. Im Werkzeug die aktuelle Konfiguration auslesen (Dump) und als Textdatei speichern.
3. Auf der Seite **Sicherung** die Datei wählen, einen Namen eintragen und **Importieren** klicken.
4. Mit **in cfg umwandeln** erzeugst du aus dem Dump eine fertige .cfg-Datei, die du unter Konfiguration weiter bearbeiten kannst.

Dumps und eigene Konfigurationen liegen im Datenordner. **Datenordner öffnen** zeigt ihn dir.

## 3a. Assistent (der einfachste Weg)

Die Seite **Assistent** führt dich in 8 Schritten vom Anschließen bis zum fertigen Flash. Jeder Schritt hat die passenden Funktionen gleich dabei, du musst nicht zwischen Seiten wechseln:

1. **Gerät erkennen:** zeigt Name, Chip und Chip-Familie (zum Beispiel RTL9210C).
2. **Rechte und Treiber:** zeigt, ob du Administrator bist, mit Knopf zum Neustart als Administrator.
3. **Sicherung:** Dump-Datei importieren. Ohne Sicherung geht es nicht weiter.
4. **Firmware wählen:** es werden nur Versionen angeboten, die zu deinem Chip passen. Die empfohlene steht oben. Dazu Konfiguration und SERIAL.
5. **SSD entfernen:** bestätigen.
6. **Vorbereiten:** lädt und richtet alles ein, startet auf Wunsch das Realtek-Werkzeug.
7. **Flashen:** im Realtek-Werkzeug auf Flash/Update klicken und warten.
8. **Prüfen:** Gerät suchen, Hardware neu einlesen. Bei Problemen weiter zu Unbrick.

**Chip und Firmware müssen zusammenpassen.** Eine Firmware für einen anderen Chip wird als „passt nicht“ markiert und das Vorbereiten ohne ausdrückliche Bestätigung verweigert. Für den RTL9210C(N) bestätigt das Repo nur die Firmware 9.34.74. Für den RTL9210B gibt es viele Versionen, empfohlen ab 1.33.44.

**Was der Chip kann:** Er reicht die SSD mit bis zu 10 Gbit/s als normales Laufwerk durch (Lesen und Schreiben ohne dieses Programm). Die Firmware, die du hier flashst, ist die der Brücke, nicht die der SSD.

## 4. Firmware

1. Wähle oben den Chip und dann eine Firmware-Version mit **Wählen**. Das Programm warnt vor Version 1.32.87 und vor Versionen unter 1.33.44 beim RTL9210B.
2. Suche unten die passende Konfiguration (.cfg) für dein Gerät. Passt keine, nutze deine eigene aus der Sicherung.
3. Wähle optional den Dump, aus dem die `SERIAL` übernommen werden soll.
4. Hake an, dass du gesichert hast und das Laufwerk entfernt ist. Erst dann wird **Vorbereiten** freigegeben.
5. **Vorbereiten** lädt die Firmware, prüft den Inhalt des Archivs, legt die Konfiguration ab, kommentiert `DISK_IPS_THRES` aus und stellt im Werkzeug die richtige Konfiguration und die neueste Firmware-Datei ein.
6. **Realtek-Werkzeug starten** öffnet UTHSB_MPtool. Dort Konfiguration und Firmware prüfen, dann auf Flash/Update klicken und warten, bis es fertig ist. Das Gehäuse dabei nicht abziehen.

## 5. Konfiguration

- Eine Konfiguration aus dem Repo oder eine eigene Datei laden. Englische Kommentare erscheinen auf Deutsch, die Einstellungen bleiben unverändert.
- Jede Variable hat ein Häkchen (aktiv oder auskommentiert), einen Wert und eine Erklärung. Wo das Repo selbst „unklar“ sagt, steht es auch hier.
- **Low-Power-Profil** setzt `U2_MAXPWR = 0xfa`, `U3_MAXPWR = 0x70` und `LATE_INIT_DISK = 0x1` für schwache Ports (Server, Raspberry Pi).
- **Änderungen in den Text übernehmen** schreibt die Werte in den Text darunter. Kommentare und Reihenfolge bleiben erhalten.
- **Speichern** legt die Datei im Datenordner ab. Werte werden geprüft, zum Beispiel muss die SERIAL höchstens 12 Zeichen haben.
- Jede Konfiguration gehört zu genau einem Gerät. Mit einer falschen Konfiguration arbeitet dein Gehäuse eventuell nicht richtig.

## 6. Unbrick

Wenn das Gehäuse nach einem Flash nicht mehr erkannt wird, führt dich diese Seite durch die Rettung über den SPI-Flash-Chip. Dafür musst du das Gehäuse öffnen können. Mit einem SPI-Programmer (zum Beispiel CH341A) ist es am sichersten. Hake die Schritte nacheinander ab. Bei den passenden Schritten gibt es Knöpfe, zum Beispiel Gerät suchen, Realtek-Werkzeug starten und Hardware neu einlesen.

## 7. Linux TRIM

Nur unter Linux. Trage den Wert `iProduct` aus `lsusb -v` ein (das Programm schlägt ihn vor, wenn es ihn findet) und klicke **Regel erzeugen**. **Regel anlegen** schreibt `/etc/udev/rules.d/10-usb-trim.rules` und lädt udev neu, dafür braucht das Programm Root-Rechte. **TRIM prüfen** zeigt `lsblk -D`.

## 8. Treiber

Für diese Gehäuse nutzt Windows die eingebauten USB-Treiber, einen eigenen Realtek-Treiber braucht man nicht. Die Seite zeigt Status, Klasse und Treiberdienst deiner Realtek-Geräte. **Gerät neu starten** und **Hardware neu einlesen** helfen, wenn ein Gerät hängt. Dafür sind Administratorrechte nötig. Starte das Programm dann mit Rechtsklick, **Als Administrator ausführen**.

## 9. Updates

### Programm

1. Trage auf der Seite **Updates** dein GitHub-Repo ein, zum Beispiel `Butchies/rtl9210-Studio`, und klicke **Speichern**.
2. Sobald in diesem Repo ein neues Release erscheint, meldet das Programm es (beim Start und alle 6 Stunden).
3. **Update installieren** lädt die Setup-Datei, prüft die Prüfsumme (wenn das Release eine `.sha256`-Datei hat) und startet den Installer. Das Programm schließt sich dabei und startet danach neu.

Ein Release sollte eine Datei `RTL9210Studio-Update-x.y.z.exe` (schlank, ohne Bibliothek) oder `RTL9210Studio-Setup-x.y.z.exe` enthalten. Das erledigt der mitgelieferte GitHub-Workflow, siehe README.md.

### Firmware-Repo

Das Programm meldet auch neue Firmware im Repo bensuperpc/rtl9210. Dieses Repo hat keine Releases, deshalb schaut das Programm auf Änderungen im Ordner firmware. Mit **Als gesehen markieren** quittierst du die Meldung.

## 10. Alles auf Deutsch

Die Oberfläche, diese Anleitung, die Beschreibungen der cfg-Variablen und die README des Repos (Seite **Anleitung**, Knopf **Repo-README auf Deutsch**) sind deutsch. Englische Kommentare in den cfg-Dateien werden beim Laden übersetzt, wenn die Option unter Updates eingeschaltet ist. Das Realtek-Werkzeug UTHSB_MPtool bleibt in seiner Originalsprache, es ist ein fremdes Programm.

## 11. Wo liegen meine Daten?

- Windows: `%APPDATA%\RTL9210Studio`
- Linux: `~/.local/share/RTL9210Studio`

Darin: `dumps`, `configs`, `firmware` (heruntergeladene Archive), `work` (entpackte Werkzeuge), `einstellungen.json` und `log.txt`.

## 12. Häufige Fragen

**Das Gerät wird nicht gefunden.** Anderes Kabel oder anderen Port testen. Ein Gehäuse ohne Laufwerk wird je nach Einstellung `DIS_SHOW_EMPTY_DISK` nicht angezeigt.

**Das Werkzeug startet nicht.** Es läuft nur unter Windows. Antivirenprogramme melden manchmal Fehlalarm bei Flash-Werkzeugen. Prüfe die Datei und erlaube sie nur, wenn du ihr traust.

**Update schlägt fehl.** Prüfe, ob das Repo richtig eingetragen ist und das Release eine Setup-Datei enthält. Im Datenordner steht `log.txt` mit Details.
