# -*- coding: utf-8 -*-
"""Schnelle Selbsttests: python tests_core.py"""
import os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "app"))
os.environ["XDG_DATA_HOME"] = tempfile.mkdtemp()
import core, de

# cfg: auskommentieren behält den Originalwert
t = "A\r\n;X\r\nDISK_IPS_THRES = 0xf\r\nU2_MAXPWR = 0x1\r\n"
r = core.apply_cfg(t, {"DISK_IPS_THRES": {"active": False, "value": None}, "U2_MAXPWR": {"active": True, "value": "0xfa"}})
assert ";DISK_IPS_THRES = 0xf" in r and "U2_MAXPWR = 0xfa" in r, r
assert "\r\n" in r
# neue Variable wird angehängt
assert core.apply_cfg("A\r\n", {"LATE_INIT_DISK": {"active": True, "value": "0x1"}}).endswith("LATE_INIT_DISK = 0x1\r\n")
# Werte prüfen
for k, v in [("SERIAL", '"1234567890123"'), ("U2_MAXPWR", "abc"), ("PRODUCT", "ohne")]:
    try: core.check_value(k, v); raise SystemExit("sollte scheitern: %s" % k)
    except ValueError: pass
for k, v in [("SERIAL", '"0129380003DD"'), ("U2_MAXPWR", "0xfa"), ("CUSTOMIZED_LED", "02 01 07"), ("PRODUCT", '"X"')]:
    core.check_value(k, v)
# Firmware-Namen
f = core.parse_fw_name("realtek_rtl9210B_fw (Version 1.32.87.082923).zip"); assert f["level"] == "bad" and f["version"] == "1.32.87.082923"
f = core.parse_fw_name("realtek_rtl9210B_fw1.35.6(station-drivers.com).zip"); assert f["level"] == "ok" and f["chip"] == "RTL9210B"
f = core.parse_fw_name("realtek_rtl9210C_fw (Version 9.34.74.091125).zip"); assert f["chip"] == "RTL9210C(N)"
assert core.vtuple("1.33.44.011824") > core.vtuple("1.33.7.191023")
# Kommentare übersetzen, Einstellungen nie
x = de.translate_cfg_comments(";Configure Start\r\nVID = 0xbda\r\n;FAN = 0x0\r\n;Lazy Initialize Disk\r\n")
assert "Konfiguration Anfang" in x and "Laufwerk verzögert" in x and ";FAN = 0x0" in x and "VID = 0xbda" in x
# TRIM
assert "RTL9210CN" in core.trim_rule("RTL9210CN")
try: core.trim_rule('x"y'); raise SystemExit("TRIM-Injektion")
except ValueError: pass
# Dateinamen
for bad in ["../x", "", ".hidden", "a/b", "x\\y"]:
    try:
        n = core.safe_name(bad)
        assert n == os.path.basename(bad) and "/" not in n and n != ""
    except ValueError:
        pass
# Repo-Namen
assert core.valid_repo("a/b") and not core.valid_repo("a b/c") and core.valid_repo("", True)
# Updater mit nachgebauter GitHub-Antwort
core.save_settings({"update_repo": "me/app"})
core._fetch_release = lambda repo: {"tag_name": "v9.0.0", "html_url": "u", "body": "n", "assets": [
    {"name": "RTL9210Studio-Setup-9.0.0.exe", "browser_download_url": "https://github.com/me/app/releases/download/v9.0.0/RTL9210Studio-Setup-9.0.0.exe"},
    {"name": "RTL9210Studio-Setup-9.0.0.exe.sha256", "browser_download_url": "https://github.com/me/app/releases/download/v9.0.0/x.sha256"}]}
st = core.check_app_update(); assert st["state"] == "neu" and st["latest"] == "9.0.0" and st["sha"], st
core._fetch_release = lambda repo: {"tag_name": "v1.0.0", "assets": []}
assert core.check_app_update()["state"] == "aktuell"
# Update-Installation: falsche Prüfsumme bricht ab, fremder Host wird abgelehnt
import hashlib
core.download_file = lambda url, dest, progress=None: open(dest, "wb").write(b"daten") or dest
core.http_get = lambda url, *a, **k: b"0" * 64 + b"  x"
try: core.install_app_update(lambda *a: None, "https://github.com/me/app/x.exe", "https://github.com/s", False); raise SystemExit("Prüfsumme")
except ValueError as e: assert "Prüfsumme" in str(e)
try: core.install_app_update(lambda *a: None, "https://evil.example/x.exe", None, False); raise SystemExit("Host")
except ValueError as e: assert "GitHub" in str(e)
core.subprocess.Popen = lambda *a, **k: None  # Installer nicht wirklich starten
core.threading.Timer = lambda *a, **k: type("T", (), {"start": lambda self: None})()
core.http_get = lambda url, *a, **k: (hashlib.sha256(b"daten").hexdigest() + "  x").encode()
r = core.install_app_update(lambda *a: None, "https://github.com/me/app/x.exe", "https://github.com/s", False); assert r["datei"].endswith("x.exe")
# Systemprüfung liefert gültige Einträge
items = core.system_check()
assert items and all(i["level"] in ("ok", "warn", "bad") and i["name"] and i["detail"] for i in items)
assert [i for i in items if i["id"] == "dateien"][0]["level"] == "ok"
assert core.chip_family("RTL9210C") == "RTL9210C(N)" and core.chip_family("PROD_RTL9210B") == "RTL9210B"
assert core.chip_family("RTL9220VA") == "RTL9220" and core.chip_family("") == ""
assert core.fw_fit("RTL9210B", "RTL9210C(N)")[0] == "bad"
assert core.fw_fit("RTL9210C(N)", "RTL9210C(N)")[0] == "ok"
assert core.fw_fit("RTL9210B", "")[0] == "unk"
_r = core.list_firmware("RTL9210C(N)")
assert any(i.get("empfohlen") and i["chip"] == "RTL9210C(N)" for i in _r["items"]), "C-Firmware muss empfohlen sein"
assert _r["items"][0]["fit"] == "ok"
_b = core.list_firmware("RTL9210B")
assert [i for i in _b["items"] if i.get("empfohlen")][0]["version"] != "1.32.87.082923"
print("Alle Tests bestanden")
