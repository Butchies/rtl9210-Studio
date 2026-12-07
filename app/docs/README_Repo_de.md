# RTL9210 (deutsche Übersetzung der Repo-README)

Dies ist eine deutsche Übersetzung der README des Repos [bensuperpc/rtl9210](https://github.com/bensuperpc/rtl9210) (Stand: Commit 5852e6f). Das Repo enthält Firmware und Werkzeuge für die USB-zu-NVMe/SATA-Brückenchips **RTL9210A** und **RTL9210B**. Sie stammen von [station-drivers.com](https://www.station-drivers.com), [Realtek](https://www.realtek.com) und anderen. Unterstütze gern station-drivers.com, eine großartige Quelle für Treiber und Firmware.

**Alle in diesem Repo beschriebenen Vorgehen geschehen auf eigenes Risiko. Bei Softwareproblemen helfen vielleicht die Hinweise im Abschnitt Unbrick.**

## Warnung

Man kann es nicht deutlich genug sagen: Ein **Gerät mit Firmware v1.32.87 auf einem RTL9210B kann deine Daten gefährden**, weil das USB-Protokoll instabil wird. __Ein Update auf mindestens v1.33.44 gilt deshalb als unbedingt nötig.__

## Firmware

Die Tabelle zeigt alle bekannten Firmware-Versionen im Ordner firmware des Repos. Zeichen: ✅ läuft, ❌ läuft nicht, ❓ unbekannt.

| Firmware-Version | RTL9201(A) | RTL9210(A) | RTL9210B | RTL9220A | RTL9210C(N) | RTL9220VA | Link |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1.20.12 | ❓ | ✅ | ❌ | ❌ | ❓ | ❓ | [Herunterladen](https://github.com/bensuperpc/rtl9210/raw/main/firmware/realtek_rtl9210_fw%2520(Version%25201.20.12) |
| 1.23.5 | ❓ | ❓ | ❓ | ❌ | ❓ | ❓ | Noch nicht gefunden |
| 1.23.9 | ❓ | ✅ | ❌ | ❌ | ❓ | ❓ | [Herunterladen](https://github.com/bensuperpc/rtl9210/raw/main/firmware/realtek_rtl9210_fw%2520(Version%25201.23.9) |
| 1.23.15 | ❓ | ✅ | ❌ | ❌ | ❓ | ❓ | [Herunterladen](https://github.com/bensuperpc/rtl9210/raw/main/firmware/realtek_rtl9210_fw%2520(Version%25201.23.15) |
| 1.24.2 | ❓ | ❓ | ✅ | ❓ | ❓ | ❓ | Noch nicht gefunden |
| 1.25.7 | ❓ | ✅ | ❌ | ❌ | ❓ | ❓ | [Herunterladen](https://github.com/bensuperpc/rtl9210/raw/main/firmware/realtek_rtl9210_fw%2520(Version%25201.25.7) |
| 1.25.14 | ❓ | ✅ | ❌ | ❌ | ❓ | ❓ | [Herunterladen](https://github.com/bensuperpc/rtl9210/raw/main/firmware/realtek_rtl9210_fw%2520(Version%25201.25.14) |
| 1.25.18 | ❓ | ✅ | ❓ | ❌ | ❓ | ❓ | [Herunterladen](https://github.com/bensuperpc/rtl9210/raw/main/firmware/realtek_rtl9210_fw%2520(Version%25201.25.18) |
| 1.27.24 | ❓ | ✅ | ❌ | ❌ | ❓ | ❓ | [Herunterladen](https://github.com/bensuperpc/rtl9210/raw/main/firmware/realtek_rtl9210_fw%2520(Version%25201.27.24) |
| 1.27.25 |  | ✅ | ❌ | ❌ | ❓ | ❓ | [Herunterladen](https://github.com/bensuperpc/rtl9210/raw/main/firmware/realtek_rtl9210_fw%2520(Version%25201.27.25) |
| 1.28.17 | ❓ | ✅ | ❌ | ❌ | ❓ | ❓ | [Herunterladen](https://github.com/bensuperpc/rtl9210/raw/main/firmware/realtek_rtl9210_fw%2520(Version%25201.28.17) |
| 1.29.8 | ❓ | ✅ | ❌ | ❌ | ❓ | ❓ | [Herunterladen](https://github.com/bensuperpc/rtl9210/raw/main/firmware/realtek_rtl9210_fw%2520(Version%25201.29.8) |
| 1.29.12 |  | ✅ | ❌ | ❌ | ❓ | ❓ | [Herunterladen](https://github.com/bensuperpc/rtl9210/raw/main/firmware/realtek_rtl9210_fw%2520(Version%25201.29.12) |
| 1.29.12.011122 | ✅ | ❓ | ✅ | ❓ | ❓ | ❓ | [Herunterladen](https://github.com/bensuperpc/rtl9210/raw/main/firmware/realtek_rtl9210AB_fw%2520(Version%25201.29.12.011122) |
| 1.29.391 | ❓ | ✅ | ❌ | ❓ | ❓ | ❓ | [Herunterladen](https://github.com/bensuperpc/rtl9210/raw/main/firmware/realtek_rtl9210_fw%2520(Version%25201.29.391) |
| 1.30.17 | ❓ | ❓ | ✅ | ❓ | ❓ | ❓ | [Herunterladen](https://github.com/bensuperpc/rtl9210/raw/main/firmware/realtek_rtl9210B_fw%2520(Version%25201.30.17) |
| 1.30.21.070622 | ❓ | ✅ | ✅ | ❓ | ❓ | ❓ | [Herunterladen](https://github.com/bensuperpc/rtl9210/raw/main/firmware/realtek_rtl9210AB_fw%2520(Version%25201.30.21.070622) |
| 1.30.24.030822 | ❓ | ❓ | ✅ | ❓ | ❓ | ❓ | [Herunterladen](https://github.com/bensuperpc/rtl9210/raw/main/firmware/realtek_rtl9210B_fw%2520(Version%25201.30.24.030822) |
| 1.30.28.081022 | ❓ | ❓ | ✅ | ❓ | ❓ | ❓ | [Herunterladen](https://github.com/bensuperpc/rtl9210/raw/main/firmware/realtek_rtl9210B_fw%2520(Version%25201.30.28.081022) |
| 1.31.17.102022 | ❓ | ❓ | ✅ | ❓ | ❓ | ❓ | [Herunterladen](https://github.com/bensuperpc/rtl9210/raw/main/firmware/realtek_rtl9210B_fw%2520(Version%25201.31.17.102022) |
| 1.31.17.102022 (2) | ❓ | ❓ | ✅ | ❓ | ❓ | ❓ | [Herunterladen](https://github.com/bensuperpc/rtl9210/raw/main/firmware/realtek_rtl9210B_fw%2520(Version%25201.31.17.102022%2520(2) |
| 1.32.16.010923 | ❓ | ❓ | ✅ | ❓ | ❓ | ❓ | [Herunterladen](https://github.com/bensuperpc/rtl9210/raw/main/firmware/realtek_rtl9210B_fw%2520(Version%25201.32.16.010923) |
| 1.32.45.041323 | ❓ | ❓ | ✅ | ❓ | ❓ | ❓ | [Herunterladen](https://github.com/bensuperpc/rtl9210/raw/main/firmware/realtek_rtl9210B_fw%2520(Version%25201.32.45.041323) |
| 1.32.49.140423 | ❓ | ❓ | ✅ | ❓ | ❓ | ❓ | [Herunterladen](https://github.com/bensuperpc/rtl9210/raw/main/firmware/realtek_rtl9210B_fw%2520(Version%25201.32.49.140423) |
| 1.32.49.140423 (Lcd) | ❓ | ❓ | ✅ | ❓ | ❓ | ❓ | [Herunterladen](https://github.com/bensuperpc/rtl9210/raw/main/firmware/realtek_rtl9210B_fw%2520(Version%25201.32.49.140423%2520(Lcd) |
| 1.32.68.062623 | ❓ | ❓ | ✅ | ❓ | ❓ | ❓ | [Herunterladen](https://github.com/bensuperpc/rtl9210/raw/main/firmware/realtek_rtl9210B_fw%2520(Version%25201.32.68.062623) |
| 1.32.87.082923 | ❓ | ❓ | ✅ | ❓ | ❓ | ❓ | [Herunterladen](https://github.com/bensuperpc/rtl9210/raw/main/firmware/realtek_rtl9210B_fw%2520(Version%25201.32.87.082923) |
| 1.32.901.120722 | ❓ | ❓ | ✅ | ❓ | ❓ | ❓ | [Herunterladen](https://github.com/bensuperpc/rtl9210/raw/main/firmware/realtek_rtl9210B_fw%2520(Version%25201.32.901.120722) |
| 1.33.5.100623 | ❓ | ❓ | ✅ | ❓ | ❓ | ❓ | - |
| 1.33.7.191023 | ❓ | ❌ | ✅ | ❓ | ❓ | ❓ | [Herunterladen](https://github.com/bensuperpc/rtl9210/raw/main/firmware/realtek_rtl9210B_fw%2520(Version%25201.33.7.191023) |
| 1.33.44.011824 | ❓ | ❓ | ✅ | ❓ | ❓ | ❓ | [Herunterladen](https://github.com/bensuperpc/rtl9210/raw/main/firmware/realtek_rtl9210B_fw%2520(Version%25201.33.44.011824) |
| 1.33.98.090324 | ❓ | ❌ | ✅ | ❓ | ❓ | ❓ | [Herunterladen](https://github.com/bensuperpc/rtl9210/raw/main/firmware/realtek_rtl9210B_fw%2520(Version%25201.33.98.090324) |
| 1.34.29.011325 | ❓ | ❌ | ✅ | ❓ | ❓ | ❓ | [Herunterladen](https://github.com/bensuperpc/rtl9210/raw/main/firmware/realtek_rtl9210B_fw1.34.29(station-drivers.com) |
| 1.34.39.032625 | ❓ | ❌ | ✅ | ❓ | ❓ | ❓ | [Herunterladen](https://github.com/bensuperpc/rtl9210/raw/main/firmware/realtek_rtl9210B_fw1.34.39(station-drivers.com) |
| 9.34.74.091125 | ❓ | ❓ | ❓ | ❓ | ✅ | ✅ | [Herunterladen](https://github.com/bensuperpc/rtl9210/raw/main/firmware/realtek_rtl9210C_fw%2520(Version%25209.34.74.091125) |
| 1.35.6.040126 | ❓ | ❌ | ✅ | ❓ | ❓ | ❓ | [Herunterladen](https://github.com/bensuperpc/rtl9210/raw/main/firmware/realtek_rtl9210B_fw1.35.6(station-drivers.com) |

## Chip-Liste

| Hardware | USB | PCIe/NVMe | SATA | Weitere Merkmale |
| --- | --- | --- | --- | --- |
| RTL9201(A) | 3.x 10 Gbit/s | - | SATA 3 | Viele Fehler |
| RTL9201R | 3.x 10 Gbit/s | - | SATA 3 | |
| RTL9210(A) | 3.x 10 Gbit/s | 3.0 x2 | SATA 3 | Manche Gehäuse unterstützen nur NVMe oder nur SATA |
| RTL9210VA | 3.x 10 Gbit/s | 3.0 x2 | SATA 3 | |
| RTL9210B | 3.x 10 Gbit/s | 3.0 x2 | SATA 3 | [RTL9210B-CG](https://www.realtek.com/Product/Index?id=4075&cate_id=786) |
| RTL9210VB | 3.x 10 Gbit/s | 3.0 x2 | SATA 3 | |
| RTL9210BPD | 3.x 10 Gbit/s | 3.0 x2 | SATA 3 | Unterstützt Power Delivery, [RTL9210BPD-CG](https://www.realtek.com/Product/Index?id=4076&cate_id=786) |
| RTL9220 (A) | 3.2 20 Gbit/s | 3.0 x4 ? | - | |
| RTL9220VA | 3.2 20 Gbit/s ? | 3.0 x4 ? | - | |
| RTL9220DP | 3.2 40 Gbit/s | 3.0 x4 | - | RAID0, RAID1 |

## Dateien und Ordner

- configure: alle Konfigurationen für die einzelnen Geräte.
- dump: alle Dumps der einzelnen Geräte.
- firmware: alle gefundenen Firmware-Versionen.

## Unterstützte Geräte

Es gibt Dutzende Geräte mit dem RTL9210B. Der Autor hat Firmware-Konfigurationen aus den Foren von [station-drivers.com](https://www.station-drivers.com/index.php/en/forum/enclosures-nvme-sata-usb-3-x/76-nvme-usb-drives-realtek-rtl9210-rtl9220-firmware-version-1-xx?start=0) gesammelt. Schau in den Ordner configure oder nutze die Werte aus dem Ordner dump, um eine eigene Konfiguration zu erstellen.

| Marke | Modell | Chip | Konfiguration | Dump | Hinweise |
| --- | --- | --- | --- | --- | --- |
| Fideco | M211CP | RTL9210B | [cfg](https://github.com/bensuperpc/rtl9210/blob/main/configure/FIDECO_M211CP.cfg) | [Dump](https://github.com/bensuperpc/rtl9210/blob/main/dump/FIDECO_M211CP.txt) | |
| Inateck | FE2025 | RTL9210B | [cfg](https://github.com/bensuperpc/rtl9210/blob/main/configure/RTL9210B_CG_INATEK_FE2025_N1.cfg) | [Dump](https://github.com/bensuperpc/rtl9210/blob/main/dump/INATEK_FE2025_N1.txt) | |
| Sabrent | EC-SNVE | RTL9210B | [cfg](https://github.com/bensuperpc/rtl9210/blob/main/configure/RTL9210B_CG_SABRANT_EC-SNVE.cfg) | | |
| Mokin | MOUD0501 | RTL9210B | | [Dump](https://github.com/bensuperpc/rtl9210/blob/main/dump/MOKiN.txt) | |
| Ugreen | CM559 | RTL9210B | [cfg](https://github.com/bensuperpc/rtl9210/blob/main/configure/RTL9210B_CG_UGREEN.cfg) | [Dump](https://github.com/bensuperpc/rtl9210/blob/main/dump/UGREEN.txt) | |
| Ugreen | CM400 | RTL9210B | [cfg](https://github.com/bensuperpc/rtl9210/blob/main/configure/RTL9210B_CG_UGREEN.cfg) | | Getestet mit Firmware 1.35.6, aktualisiert von 1.29.38 (SERIAL auf die des Geräts gesetzt). Behebt zufällige Verbindungsabbrüche und ein 0-Byte-Laufwerk „nicht initialisiert“ nach dem erneuten Verbinden. Das Gehäuse wird ohne Laufwerk ausgeblendet (`DIS_SHOW_EMPTY_DISK = 0x1`), deshalb wurde mit eingebautem NVMe geflasht |
| Ugreen | CM767 | RTL9210 | [cfg](https://github.com/bensuperpc/rtl9210/blob/main/configure/Ugreen_CM767.cfg) | [Dump](https://github.com/bensuperpc/rtl9210/blob/main/dump/Ugreen_CM767.txt) | |
| SmallRig | SD-01 | RTL9210B | | [Dump](https://github.com/bensuperpc/rtl9210/blob/main/dump/SMALLRIG_SD-01.txt) | |
| MKUO | SD-01 | RTL9210(B ?) | | | |
| Orico | M2PJM-C3 | RTL9210 | [cfg](https://github.com/bensuperpc/rtl9210/blob/main/configure/RTL9210_ORICO_M2PJM-C3.cfg) | [Dump](https://github.com/bensuperpc/rtl9210/blob/main/dump/ORICO_M2PJM-C3.txt) | |
| Orico | PWDM2-G2(A) | RTL9210B | [cfg](https://github.com/bensuperpc/rtl9210/blob/main/configure/RTL9210B_CG_ORICO_PWDM2-G2.cfg) | [Dump](https://github.com/bensuperpc/rtl9210/blob/main/dump/ORICO_PWDM2-G2.txt) | |
| Orico | AM2C3-G2 | RTL9210B | [cfg](https://github.com/bensuperpc/rtl9210/blob/main/configure/RTL9210B_CG.cfg) | [Dump](https://github.com/bensuperpc/rtl9210/blob/main/dump/ORICO_NVME_AM2C3-G2.txt) | |
| Orico | TCM2M-C3 | RTL9210B | [cfg](https://github.com/bensuperpc/rtl9210/blob/main/configure/Orico_TCM2M-C3.cfg) | [Dump](https://github.com/bensuperpc/rtl9210/blob/main/dump/Orico_TCM2M-C3.txt) | |
| Orico | HM2-G2 | RTL9210B | [cfg](https://github.com/bensuperpc/rtl9210/blob/main/configure/ORICO_HM2_G2.cfg) | [Dump](https://github.com/bensuperpc/rtl9210/blob/main/dump/ORICO_HM2-G2.txt) | Getestet mit Firmware 1.34.39. Die neueste Firmware im Werkzeug auswählen, sie ist nicht die Voreinstellung |
| Unionsine | MD202 | RTL9210B | [cfg](https://github.com/bensuperpc/rtl9210/blob/main/configure/RTL9210B_CG_UNIONSINE_MD202.cfg) | [Dump](https://github.com/bensuperpc/rtl9210/blob/main/dump/UNIONSINE_MD202.txt) | |
| UniAccessories | ? | RTL9210B | [cfg](https://github.com/bensuperpc/rtl9210/blob/main/configure/RTL9210B_CG_UniAccessories.cfg) | [Dump](https://github.com/bensuperpc/rtl9210/blob/main/dump/UniAccessories.txt) | |
| Lexar | E300 | RTL9210B | [cfg](https://github.com/bensuperpc/rtl9210/blob/main/configure/LEXAR_E300.cfg) | [Dump](https://github.com/bensuperpc/rtl9210/blob/main/dump/LEXAR_E300.txt) | |
| Fideco | M210 | RTL9210C(N) | [Standard](https://github.com/bensuperpc/rtl9210/blob/main/configure/Fideco-M210-RTL9210-default.cfg), [Boot mit wenig Strom](https://github.com/bensuperpc/rtl9210/blob/main/configure/Fideco-M210-RTL9210-HighCompatibilityforBoot.cfg) | | |
| HAGiBiS | MC100 Pro | RTL9210B | [cfg](https://github.com/bensuperpc/rtl9210/blob/main/configure/HAGiBiS_MC100_Pro.cfg) | [Dump](https://github.com/bensuperpc/rtl9210/blob/main/dump/HAGiBiS_MC100_Pro.txt) | |

## Firmware flashen

**Warnung: Das Flashen kann dein Gerät unbrauchbar machen oder dauerhaft beschädigen. Alles auf eigenes Risiko. Der Autor des Repos haftet nicht für Schäden. Wenn dein Gerät nicht mehr geht, versuche den Abschnitt Unbrick.**

**Hinweis: Das Update-Werkzeug gibt es nur für Windows. Unter Linux mit Wine oder in einer virtuellen Maschine funktioniert es schlecht.**

1. Lade die **passende** und neueste Firmware aus dem Ordner firmware herunter.
2. Entpacke das Archiv.
3. Verbinde das Gerät mit dem Computer.
4. Starte das Update-Werkzeug (zum Beispiel UTHSB_MPtool) aus dem Firmware-Archiv.
5. Lies mit dem Werkzeug die Konfiguration deines Geräts aus (Dump) und speichere sie.
6. Trenne das Gehäuse vom Computer.
7. Entferne das NVMe/SATA-Laufwerk.
8. Verbinde das Gerät wieder mit dem Computer.
9. Kopiere die Konfigurationsdatei (.cfg) deines Geräts aus dem Ordner configure in den Ordner configure des Update-Werkzeugs.
10. Ändere in der Konfigurationsdatei die `SERIAL` passend zu deinem Dump, **falls sie dort steht**. (Optional, aber empfohlen)
11. Kommentiere `DISK_IPS_THRES` in der Konfigurationsdatei mit einem `;` aus. (Optional, aber empfohlen)
12. Starte das Update-Werkzeug aus dem Firmware-Archiv.
13. Wähle die Konfigurationsdatei (.cfg) deines Geräts.
14. Klicke auf die Schaltfläche zum Flashen/Aktualisieren und warte, bis der Vorgang fertig ist.

In RTL9210 Studio erledigt die Seite Firmware die Schritte 1, 2, 9, 10 und 11 für dich. Die Schritte mit dem Werkzeug selbst bleiben bei dir.

## Konfiguration

Dieser Abschnitt beschreibt, wie die Firmware deines Geräts in cfg-Dateien eingestellt wird. Alle Konfigurationen liegen im Ordner configure. Du kannst auch Werte aus dem Ordner dump nutzen, um eine eigene zu erstellen.

**Jede Konfiguration gehört zu genau einem Gerät. Mit einer falschen Konfiguration arbeitet dein Gehäuse eventuell nicht richtig.**

| Variable | Beispielwert | Beschreibung |
| --- | --- | --- |
| U2PHY | 02 f4 9b e0 e1 | USB-2.0-Einstellungen der physikalischen Schicht |
| U3PHY | 02 d4 09 00 d5 00 80 | USB-3.0-Einstellungen der physikalischen Schicht |
| VID | 0x0bda | Hersteller-ID (Vendor ID) |
| PID | 0x9210 | Produkt-ID (Product ID) |
| MANUFACTURE | "Unionsine" | Name des Herstellers |
| PRODUCT | "MD202" | Name des Produkts |
| SERIAL | "012345679545" | Seriennummer, 12 Zeichen, pro Gerät einmalig |
| SCSI_PRODUCT | "Unionsine MD202 " | SCSI-Produktname |
| SCSI_VENDOR | "n/a" | SCSI-Herstellername |
| CFEXPRESS | 0x0 | CFExpress-Kartenleser aktivieren (immer 0x0) |
| USB_SELF_PWR | 0x0 | Gerät hat eigene Stromversorgung (unklar) |
| LED | 0x1 | Auf 0x1 setzen, wenn das Gerät eine LED hat |
| DISK_HOTPLUG | 0x0 | Hot-Plug des Laufwerks erlauben (sehr oft 0x0) |
| PINMUX1 | 0x0 | Pin-Belegung, erster Satz |
| PINMUX2 | 0x0 | Pin-Belegung, zweiter Satz |
| U2_MAXPWR | 0xfa | Gemeldeter Strombedarf an USB 2.0. 0xfa begrenzt auf 2,5 W (Grenze eines USB-A-Ports). Sagt nichts über den echten Verbrauch |
| U3_MAXPWR | 0x70 | Gemeldeter Strombedarf an USB 3.x. 0x70 begrenzt auf 4,5 W (Grenze eines USB-A-Ports). Sagt nichts über den echten Verbrauch |
| ASPMDIS | 0x0 | Aktive Energieverwaltung (ASPM) ein- oder ausschalten |
| PCIE_REFCLK | 0x0 | PCIe-Referenztakt |
| PCIE_PWRCUT_THRES | 0x5 | Schaltet PCIe nach Leerlauf ab (1 Einheit = 1 Minute). Das Repo empfiehlt, die Zeile auszukommentieren |
| DISK_IPS_THRES | 0x1 | Schaltet den PCI-Bus nach einer Zeit ohne Zugriff ab, um Strom zu sparen. Beim Flashen auskommentieren (;) |
| SWR_1_2V | 0x0 | unklar |
| EN_U1U2 | 0x1 | Auf 0x1: USB-3.0-Link-Energieverwaltung aktiv |
| EN_UPS | 0x1 | USB-Energiesparen aktiv (unklar) |
| PD | 0x1 | Power Down (Abschalten) |
| CUSTOMIZED_LED | 02 01 07 | Eigenes LED-Verhalten |
| SUSPEND_LED_OFF | 0x1 | unklar |
| FORCE_USB_SPEED | 0x0 | Bestimmte USB-Geschwindigkeit erzwingen (unklar) |
| FORCE_PCIE_SPEED | 0x0 | Bestimmte PCIe-Geschwindigkeit erzwingen (unklar) |
| FORCE_USB_QUIRK | 0x0 | unklar |
| FORCE_PCIE_QUIRK | 0x0 | unklar |
| FAN | 0x0 | Auf 0x1, wenn das Gehäuse einen Lüfter hat |
| DIS_SHOW_EMPTY_DISK | 0x1 | Auf 0x1: Gehäuse wird auch ohne eingebautes NVMe/SATA-Laufwerk angezeigt |
| FORCE_SATA_NORMAL_DMA | 0x0 | SATA zwingen, normales DMA zu nutzen |
| RM_INTERNAL_RD | 0x0 | unklar |
| HS_AUTO_SWITCH | 0x0 | unklar |
| UART_DBG_PIN | 0x0 | UART-Debug-Pin |
| UART_BAUD_RATE | 0x0 | UART-Baudrate |
| FINGER_PRINT_EN | 0x0 | Fingerabdruck-Anmeldung aktivieren |
| CUSTOMIZED_DISK_IDENTIFY | 0x0 | unklar |
| HW_LED_CFG | 0x0 | unklar |
| CDROM_CFG | 0x0 | unklar |
| SUPPORT_HID | 0x0 | unklar |
| LATE_INIT_DISK | 0x0 | Der Controller startet erst sich selbst, danach das Laufwerk, bevor es UEFI/Betriebssystem gezeigt wird. Hilft an schwachen Ports |
| SCSI_WP_PIN | 0x0 | SCSI-Schreibschutz-Pin (unklar) |
| SD_MMC_TYPE | 0x0 | unklar |
| FORCE_PORT_TYPE | 0x0 | unklar |
| BCDDEVICE | 0x0 | unklar |
| SUSPEND_DISK_OFF | 0x7 | unklar |
| SCSI_WB_PIN | 0x0 | unklar |
| CUSTOMIZED_FEATURE | 0x0 | unklar |
| PERIPH_API | 0x0 | unklar |
| RAID_CFG | 0x0 | unklar |

## Hinweise für Umgebungen mit wenig Strom (interne USB-Ports von Servern und Raspberry Pi)

Das Gerät prüft beim Anschließen und Einschalten den verfügbaren Strom und schaltet von USB 3.0 auf USB 2.0 zurück, wenn es ihn für zu knapp hält. Das hat mehrere Nachteile:

1. UASP-Unterstützung geht verloren.
2. Dadurch gehen auch TRIM und Discard verloren.

Die Folge ist ein deutlich schnellerer Verschleiß des Speichers, wenn man es nicht behebt, dazu der offensichtliche Geschwindigkeitsverlust. Wird das Gerät an einem internen Serverport ohne zusätzliche Stromversorgung genutzt, sollten `U3_MAXPWR` und `U2_MAXPWR` auf die Grenzwerte des Ports gesetzt werden (siehe Tabelle).

Die Tabelle zeigt Höchststrom und Einstellung eines normalen USB-A-Ports für USB 2.0 und 3.x. Der Autor empfiehlt, die USB-Unterstützung auf einem Server zu testen, bevor die Platte in Betrieb geht. Ein gutes Werkzeug dafür ist shredOS zusammen mit den Linux-Befehlen, mit denen sich über `lsusb -t` das genutzte USB-Protokoll und die UASP-Unterstützung prüfen lassen.

| USB-Generation | U2_MAXPWR / U3_MAXPWR | Standardwert (hex) | Max. Strom | Max. Leistung | Hinweis |
| --- | --- | --- | --- | --- | --- |
| USB 2.0 | U2_MAXPWR | 0xfa | 500 mA | 2,5 W | Grenzwert für jedes Laufwerk (SATA oder NVMe nicht empfohlen) |
| USB 3.0, 3.1 und 3.2 | U3_MAXPWR | 0x70 | 896 mA | 4,5 W | Stromsparende SATA-Laufwerke sind in Ordnung |

MAXPWR meldet dem übergeordneten Controller (Chipsatz des Mainboards) nur den erwarteten Verbrauch.

Um den Verbrauch wirklich zu senken, sind weitere Schritte nötig: Die cfg-Einstellung `LATE_INIT_DISK = 0x1` lässt den Controller den ASIC (den RTL9210) und das Laufwerk nacheinander starten. So haben alle Teile Zeit,

1. den Controller vollständig zu initialisieren,
2. das Laufwerk vollständig zu initialisieren,
3. dem BIOS/UEFI das Vorhandensein beider zu melden.

Die Änderung scheint außerdem für eine ausführlichere Kommunikation zu sorgen, sodass das System beim Start nicht hängen bleibt, wenn es die Geräte am USB-Bus prüft. Beim Einschalten startet die SSD ihren Flash-Controller, lädt die Flash Translation Layer (FTL) in den Cache und antwortet auf den SATA-Handshake. Messungen mit dem Oszilloskop zeigen: Der Start einer SATA-SSD gleicht einem aktiven Lesezyklus, mit kurzen Spitzen zwischen 2,0 W und 3,5 W, bevor der Verbrauch im Leerlauf unter 0,5 W fällt, sobald das Betriebssystem übernimmt. Der parallele Standardablauf des Controllers kann zu Spitzen über den üblichen 4,5 W führen, wenn Controller und Laufwerk gleichzeitig starten.

## TRIM-Unterstützung unter Proxmox (und möglicherweise anderen Linux-Systemen)

*Nur mit NVMe-Laufwerken getestet.*

Linux übernimmt TRIM-Unterstützung für RTL9210(x)-Gehäuse nur zögerlich, oft muss man sie von Hand erzwingen. Wenn du von USB bootest, solltest du außerdem das Grub-Timeout erhöhen, damit das System genug Zeit hat, alle Geräte zu finden. 20 Sekunden reichen.

Prüfe zuerst, ob TRIM unterstützt wird (unwichtige Laufwerke sind entfernt):

```
root@mypve:~# lsblk -D | grep sde
NAME               DISC-ALN DISC-GRAN DISC-MAX DISC-ZERO
sde                       0         0        0         0
├─sde1                    0         0        0         0
```

Die Nullen zeigen: Weder das Blockgerät (die Platte) noch die Partitionen unterstützen derzeit TRIM.

Um das zu ändern, erzwingen wir die Erkennung auf Systemebene. Lies zuerst den Gerätenamen aus (Unwichtiges entfernt):

```
root@mypve:~# lsusb -v
Bus 003 Device 002: ID 0bda:9210 Realtek Semiconductor Corp. RTL9210 M.2 NVME Adapter
  idVendor           0x0bda Realtek Semiconductor Corp.
  idProduct          0x9210 RTL9210 M.2 NVME Adapter
  iProduct                2 RTL9210CN
```

Merke dir den Wert von `iProduct`, hier `RTL9210CN`. Du brauchst ihn für diese Datei mit einer eigenen udev-Regel:

```
root@mypve:~# nano /etc/udev/rules.d/10-usb-trim.rules
ACTION=="add|change", ATTRS{product}=="RTL9210CN", SUBSYSTEM=="scsi_disk", ATTR{provisioning_mode}="unmap"
```

Jetzt wird die Regel angewendet:

```
root@mypve:~# udevadm control --reload-rules
root@mypve:~# udevadm trigger
```

Danach meldet das Gerät TRIM-Unterstützung, die Partitionen noch nicht.

```
root@mypve:~# lsblk -D | grep sde
sde                       0      512B       4G         0
├─sde1                    0      512B       4G         0
```

In RTL9210 Studio erzeugt die Seite Linux TRIM die Regel für dich.

## Eigene Konfiguration erstellen

Mit dem Ordner dump kannst du die Werte deines Geräts ermitteln.

1. Suche die Dump-Datei deines Geräts im Ordner dump oder im Internet.
2. Lege im Ordner configure eine neue Datei mit dem Namen deines Geräts und der Endung `.cfg` an.
3. Kopiere den Inhalt der Dump-Datei in die neue Datei.
4. Entferne die ersten 3 Zeilen der Dump-Datei. Sie beginnen mit einer Zeile aus `*`, enthalten in der zweiten Zeile den Gerätenamen und haben in der dritten Zeile wieder eine Zeile aus `*`.
5. Entferne Variablen mit dem Wert `n/a`. (Optional)
6. Ersetze `:` durch `=` bei den Variablen.
7. Kommentiere `DISK_IPS_THRES` aus, indem du `;DISK_IPS_THRES = 0x1` schreibst. (Optional)
8. Starte das Update-Werkzeug (zum Beispiel UTHSB_MPtool), wähle die neue Konfigurationsdatei und flashe.

In RTL9210 Studio macht der Knopf „in cfg umwandeln“ auf der Seite Sicherung die Schritte 3 bis 6 automatisch.

## Unbrick

Wenn dein Gerät nicht mehr geht, kannst du versuchen, es so zu retten:

1. Trenne das Gerät vom Computer und entferne das NVMe/SATA-Laufwerk.
2. Baue das Gehäuse auseinander und finde den Flash-Chip, meist ein 8-poliger Chip mit 2 x 3 mm. Beschriftung zum Beispiel P25Q40SH, FM25Q04A oder PUYA P25D40H.
3. Suche das Datenblatt des Flash-Chips und finde die Pins CS# und VCC oder CS# und Hardware-Reset. Meist ist VCC Pin 8 und CS# Pin 1.
4. Schließe CS# und VCC kurz, oder besser: nutze einen SPI-Programmer wie den CH341A. Mit einem SPI-Programmer entfallen die nächsten Schritte, du flashst die Firmware direkt.
5. Starte das Realtek-Update-Werkzeug (zum Beispiel UTHSB_MPtool).
6. Verbinde das Gehäuse mit dem Computer und halte den Kurzschluss. Halte ihn 10 bis 15 Sekunden oder bis der Computer oder das Werkzeug das Gerät erkennt.
7. Starte das Realtek-Update-Werkzeug (zum Beispiel UTHSB_MPtool).
8. Klicke auf die Schaltfläche zum Flashen/Aktualisieren und warte, bis der Vorgang fertig ist.

## Firmware-Änderungsprotokoll

### 1.23.9.100520 (05.10.2020)

- Eigenen Befehl hinzugefügt.
- Problem bei der Wiederaufnahme nach USB-Stromunterbrechung an SATA behoben.
- SATA-Reset-Problem behoben, wenn das Laufwerk verloren geht.
- LED-Verhalten für Kinsea KS10 aktualisiert.
- Problem mit dem Geschwindigkeitstest von Fulllink-MacBook-Laufwerken behoben.

### 1.23.5.09320 (03.09.2020)

- USB-HID-Schnittstelle unterstützt.
- Kompatibilität mit RTL9210B verbessert.
- RTL9210C_PD/RTL9210C_CG unterstützt.
- Kompatibilität der CD-ROM-Funktion verbessert.
- Orico-LED-Verhalten im Ruhezustand (RGB) hinzugefügt.
- Security-API unterstützt.
- LED-Verhalten für Kinsea KS10 hinzugefügt.
- LED-Verhalten für IOmaster M204 hinzugefügt.
- LED-Verhalten für SSI_6431_fp hinzugefügt.
- OPAL-Kompatibilität verbessert.

### 1.27.25.072921 (29.07.2021)

- Dieses Firmware-Update verbessert die Stabilität mit den NVMe-SSDs Samsung 980 Pro und Western Digital SN550.
- Das Verhalten der Betriebs-LED unter Windows und auf Intel-Macs wurde verbessert: Nach dem sicheren Auswerfen sollte die LED ausgehen (oder langsam blinken) und anzeigen, dass das Laufwerk sicher abgezogen werden kann. Das Update wird für alle empfohlen, die Verbindungsprobleme mit Samsung 980 Pro oder WD SN550 hatten.

### 1.29.8.122921 (Datum unbekannt)

- Problem behoben, bei dem die HDD/SSD nicht erkannt wurde oder am Mac immer wieder getrennt wurde.

### 1.29.12.011122 (Datum unbekannt)

- Kompatibilität mit Samsung-M.2-SSDs und dem Samsung Data Migration Tool behoben.

### 1.30.17.070622 (Datum unbekannt)

- Problem mit langsamer Geschwindigkeit behoben.

### 1.30.21.070622 (Datum unbekannt)

- Zufällige 4K-Leseleistung verbessert.

### 1.31.17.102022, 1.32.16.010923, 1.32.45.041323, 1.32.49.140423

- Keine Angaben im Repo.

### 1.32.68.062623 (28.06.2023)

- Keine Angaben im Repo.

### 1.32.87.082923 (29.08.2023)

- Behebt USB-Link-Instabilität, die bei manchen SSD-Modellen an Linux-PCs auftrat, darunter die Solidigm P41 Plus. Enthält Kompatibilitätskorrekturen in bestimmten Fällen, unter anderem für die Samsung 980 Pro. **Laut Warnung oben trotzdem nicht empfohlen.**

### 1.32.901.120722, 1.33.5.100623, 1.33.7.191023

- Keine Angaben im Repo (1.33.7.191023 vom 19.10.2023).

### 1.33.44.011824 (18.01.2024)

- Verbesserte Kompatibilität.

### 1.33.98.090324 (03.09.2024)

- Höhere Geschwindigkeit bei manchen SSDs (mehr dazu auf [station-drivers.com](https://www.station-drivers.com/index.php/en/forum/enclosures-nvme-sata-usb-3-x/632-realtek-rtl9210b-nvme-usb-3-1-controller-firmware-version-1-33-98-090324)).

### 1.34.29.011325 (04.01.2025)

- Behebt zufällige SSD-Verbindungsabbrüche.

### 1.34.39.032625 (13.01.2025)

- Keine Angaben im Repo.

## Mitmachen

Du kannst gern zum Repo beitragen, mit einem Pull Request oder per E-Mail an den Autor (bensuperpc [at] gmail.com). Ausführbare Dateien nimmt er aus Sicherheitsgründen nicht an.

## Quellen

- [www.station-drivers.com](https://www.station-drivers.com/index.php/en/forum/enclosures-nvme-sata-usb-3-x/76-nvme-usb-drives-realtek-rtl9210-rtl9220-firmware-version-1-xx?start=0)
- [Konfiguration](https://www.station-drivers.com/index.php/en/forum/enclosures-nvme-sata-usb-3-x/76-nvme-usb-drives-realtek-rtl9210-rtl9220-firmware-version-1-xx?start=60#718)
- [Sabrent EC-SNVE Firmware](https://downloads.sabrent.com/product/ec-snve-firmware-update/)
- [Stable NVME Adapter Discussion bei Anand Tech](https://forums.anandtech.com/threads/stable-nvme-usb-adapter.2572973/)
- [Beispiel für technische Daten eines HPE-Servers](https://www.hpe.com/us/en/collaterals/collateral.a00008180enw.html)
