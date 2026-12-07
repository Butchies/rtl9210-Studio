# -*- coding: utf-8 -*-
"""Deutsche Texte: Beschreibung der .cfg-Variablen und Übersetzung der englischen Kommentare
in den Original-cfg-Dateien aus dem Repo bensuperpc/rtl9210.

Die Beschreibungen folgen der README des Repos. Wo das Repo selbst ein "?" hat,
steht auch hier "unklar".
"""
import re

# name -> (Beispielwert, Beschreibung)
CFG_VARS = {
    "U2PHY": ("02 f4 9b e0 e1", "USB-2.0-Einstellungen der physikalischen Schicht"),
    "U3PHY": ("02 d4 09 00 d5 00 80", "USB-3.0-Einstellungen der physikalischen Schicht"),
    "VID": ("0x0bda", "Hersteller-ID (Vendor ID)"),
    "PID": ("0x9210", "Produkt-ID (Product ID)"),
    "MANUFACTURE": ('"Unionsine"', "Name des Herstellers"),
    "PRODUCT": ('"MD202"', "Name des Produkts"),
    "SERIAL": ('"012345679545"', "Seriennummer, 12 Zeichen, pro Gerät einmalig"),
    "SCSI_PRODUCT": ('"Unionsine MD202 "', "SCSI-Produktname"),
    "SCSI_VENDOR": ('"n/a"', "SCSI-Herstellername"),
    "CFEXPRESS": ("0x0", "CFExpress-Kartenleser aktivieren (immer 0x0)"),
    "USB_SELF_PWR": ("0x0", "Gerät hat eigene Stromversorgung (unklar)"),
    "LED": ("0x1", "Auf 0x1 setzen, wenn das Gerät eine LED hat"),
    "DISK_HOTPLUG": ("0x0", "Hot-Plug des Laufwerks erlauben (sehr oft 0x0)"),
    "PINMUX1": ("0x0", "Pin-Belegung, erster Satz"),
    "PINMUX2": ("0x0", "Pin-Belegung, zweiter Satz"),
    "U2_MAXPWR": ("0xfa", "Gemeldeter Strombedarf an USB 2.0. 0xfa begrenzt auf 2,5 W (Grenze eines USB-A-Ports). Sagt nichts über den echten Verbrauch"),
    "U3_MAXPWR": ("0x70", "Gemeldeter Strombedarf an USB 3.x. 0x70 begrenzt auf 4,5 W (Grenze eines USB-A-Ports). Sagt nichts über den echten Verbrauch"),
    "ASPMDIS": ("0x0", "Aktive Energieverwaltung (ASPM) ein- oder ausschalten"),
    "PCIE_REFCLK": ("0x0", "PCIe-Referenztakt"),
    "PCIE_PWRCUT_THRES": ("0x5", "Schaltet PCIe nach Leerlauf ab (1 Einheit = 1 Minute). Das Repo empfiehlt, die Zeile auszukommentieren"),
    "DISK_IPS_THRES": ("0x1", "Schaltet den PCI-Bus nach einer Zeit ohne Zugriff ab, um Strom zu sparen. Beim Flashen auskommentieren (;)"),
    "SWR_1_2V": ("0x0", "unklar"),
    "EN_U1U2": ("0x1", "Auf 0x1: USB-3.0-Link-Energieverwaltung aktiv"),
    "EN_UPS": ("0x1", "USB-Energiesparen aktiv (unklar)"),
    "PD": ("0x1", "Power Down (Abschalten)"),
    "CUSTOMIZED_LED": ("02 01 07", "Eigenes LED-Verhalten"),
    "SUSPEND_LED_OFF": ("0x1", "unklar"),
    "FORCE_USB_SPEED": ("0x0", "Bestimmte USB-Geschwindigkeit erzwingen (unklar)"),
    "FORCE_PCIE_SPEED": ("0x0", "Bestimmte PCIe-Geschwindigkeit erzwingen (unklar)"),
    "FORCE_USB_QUIRK": ("0x0", "unklar"),
    "FORCE_PCIE_QUIRK": ("0x0", "unklar"),
    "FAN": ("0x0", "Auf 0x1, wenn das Gehäuse einen Lüfter hat"),
    "DIS_SHOW_EMPTY_DISK": ("0x1", "Auf 0x1: Gehäuse wird auch ohne eingebautes NVMe/SATA-Laufwerk angezeigt"),
    "FORCE_SATA_NORMAL_DMA": ("0x0", "SATA zwingen, normales DMA zu nutzen"),
    "RM_INTERNAL_RD": ("0x0", "unklar"),
    "HS_AUTO_SWITCH": ("0x0", "unklar"),
    "UART_DBG_PIN": ("0x0", "UART-Debug-Pin"),
    "UART_BAUD_RATE": ("0x0", "UART-Baudrate"),
    "FINGER_PRINT_EN": ("0x0", "Fingerabdruck-Anmeldung aktivieren"),
    "CUSTOMIZED_DISK_IDENTIFY": ("0x0", "unklar"),
    "HW_LED_CFG": ("0x0", "unklar"),
    "CDROM_CFG": ("0x0", "unklar"),
    "SUPPORT_HID": ("0x0", "unklar"),
    "LATE_INIT_DISK": ("0x0", "Der Controller startet erst sich selbst, danach das Laufwerk, bevor es UEFI/Betriebssystem gezeigt wird. Hilft an schwachen Ports"),
    "SCSI_WP_PIN": ("0x0", "SCSI-Schreibschutz-Pin (unklar)"),
    "SD_MMC_TYPE": ("0x0", "unklar"),
    "FORCE_PORT_TYPE": ("0x0", "unklar"),
    "BCDDEVICE": ("0x0", "unklar"),
    "SUSPEND_DISK_OFF": ("0x7", "unklar"),
    "SCSI_WB_PIN": ("0x0", "unklar"),
    "CUSTOMIZED_FEATURE": ("0x0", "unklar"),
    "PERIPH_API": ("0x0", "unklar"),
    "RAID_CFG": ("0x0", "unklar"),
}

# Englische Kommentare aus den Original-cfg-Dateien -> Deutsch (exakt, ohne führendes ';')
COMMENTS = {
    "Configure Start": "Konfiguration Anfang",
    "Configure End": "Konfiguration Ende",
    "=================FW Configure=================": "=================Firmware-Konfiguration=================",
    "=================Tool Configure=================": "=================Werkzeug-Konfiguration=================",
    "PARTITION: GPT, MBR": "PARTITION: GPT, MBR",
    "LABEL max allowed - characters": "LABEL: maximal erlaubte Zeichenzahl siehe Werkzeug",
    "FORMAT: NTFS, exFAT": "FORMAT: NTFS, exFAT",
    "CUSTOMIZED_LED is 15 bytes": "CUSTOMIZED_LED hat 15 Bytes",
    "10 minutes of idle time will disable pcie power": "10 Minuten Leerlauf schalten die PCIe-Stromversorgung ab",
    "0 minutes of idle time will disable pcie power": "0 Minuten Leerlauf: PCIe-Abschaltung deaktiviert",
    "10 minutes of idle time will disable disk power": "10 Minuten Leerlauf schalten die Stromversorgung des Laufwerks ab",
    "5 minutes of idle time will disable disk power": "5 Minuten Leerlauf schalten die Stromversorgung des Laufwerks ab",
    '"0123" for Dec, "0x0123" for Hex, max 12 digits': '"0123" für dezimal, "0x0123" für hexadezimal, höchstens 12 Stellen',
    "without drive enclosure is seen by Windows - good for firmware update": "ohne Laufwerk wird das Gehäuse von Windows erkannt - gut für das Firmware-Update",
    "responsible for turning off power to PCI bus by timeout for energy saving (it helped at cloning)": "schaltet den PCI-Bus nach einer Zeit ohne Zugriff ab, um Strom zu sparen (half beim Klonen)",
    "compatibility setting for Compact Flash Express standard (not supported on external enclosures)": "Kompatibilitätseinstellung für den Standard CompactFlash Express (bei externen Gehäusen nicht unterstützt)",
    "blue light on all the time and flashes when it works, as opposed to no light when not in use": "blaue LED leuchtet dauerhaft und blinkt bei Zugriff, statt bei Nichtnutzung aus zu sein",
    "Enclosure with or without fan On-0x1 Off-0x0": "Gehäuse mit oder ohne Lüfter: an = 0x1, aus = 0x0",
    "Enable or disable U1U2 - USB 3.0 Link Power Management - See Microsoft Documentation": "U1/U2 ein- oder ausschalten (USB-3.0-Link-Energieverwaltung), siehe Microsoft-Dokumentation",
    "write protection switch present 0xa": "Schreibschutzschalter vorhanden: 0xa",
    "UART serial port DEBUG PIN": "UART-Schnittstelle: Debug-Pin",
    "Lazy Initialize Disk": "Laufwerk verzögert initialisieren",
    "LED Light Profile": "LED-Profil",
    "HID bus support": "HID-Bus-Unterstützung",
    "Custom disk identification": "Eigene Laufwerkskennung",
    "CDROM configuration file": "CD-ROM-Konfigurationsdatei",
    "SN von Gehäuse anpassen - Adjust SN of Enclosure": "Seriennummer des Gehäuses anpassen",
    "Anpassen mit aus (false) oder Zeit in minuten. z.b. 10": "Anpassen mit aus (false) oder Zeit in Minuten, zum Beispiel 10",
    "Adjust with off (false) or time in minutes. E.g. 10": "Anpassen mit aus (false) oder Zeit in Minuten, zum Beispiel 10",
    "idle time till disable pcie power\\sleep time setting (0x00 0 min / 0x01 1 min / 0x0A 10 mins / 0x1E 30 mins / 0x3C 60 mins)":
        "Leerlaufzeit bis zur Abschaltung von PCIe bzw. Ruhezeit (0x00 = 0 Min. / 0x01 = 1 Min. / 0x0A = 10 Min. / 0x1E = 30 Min. / 0x3C = 60 Min.)",
    "Enable or disable active power management Open: 0x1 - Close: 0x0 - Opened the device will always maintain high power.For WinToGo set it 0x1,for storage 0x0.":
        "Aktive Energieverwaltung ein- oder ausschalten. Offen: 0x1, geschlossen: 0x0. Offen bedeutet, das Gerät bleibt immer im Hochleistungsmodus. Für Windows To Go 0x1, für normalen Speicher 0x0.",
    "??? USB enclosure to the USB port LED is 1 - active , while 0x0 - disabled": "??? LED des USB-Gehäuses am USB-Port: 1 = aktiv, 0x0 = aus",
}
_RE_COMMENT_START = re.compile(r"^(\s*;)(.*?)(\r?)$")


def translate_cfg_comments(text: str) -> str:
    """Übersetzt bekannte englische Kommentarzeilen. Zeilen mit Einstellungen bleiben unberührt."""
    out = []
    for line in text.split("\n"):
        m = _RE_COMMENT_START.match(line)
        if m:
            body = m.group(2).strip()
            # auskommentierte Einstellung (;NAME = wert) nie anfassen
            if not re.match(r"^[A-Z0-9_]+\s*=", body):
                if body in COMMENTS:
                    line = m.group(1) + COMMENTS[body] + m.group(3)
                elif body.startswith("Configure Start "):
                    line = m.group(1) + "Konfiguration Anfang " + body[len("Configure Start "):] + m.group(3)
        out.append(line)
    return "\n".join(out)
