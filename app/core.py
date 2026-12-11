# -*- coding: utf-8 -*-
"""Kernfunktionen von RTL9210 Studio (nur Standardbibliothek)."""
import hashlib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
import zipfile
from datetime import datetime

import de
import version as V

IS_WIN = platform.system() == "Windows"
UA = "RTL9210Studio/" + V.VERSION
NO_WINDOW = 0x08000000 if IS_WIN else 0  # CREATE_NO_WINDOW


# ---------------------------------------------------------------- Pfade / Einstellungen
def base_dir():
    """Ordner des Programms (auch im PyInstaller-Paket)."""
    return getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))


def data_dir():
    if IS_WIN:
        root = os.environ.get("APPDATA") or os.path.expanduser("~")
    else:
        root = os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share")
    p = os.path.join(root, V.APP_ID)
    os.makedirs(p, exist_ok=True)
    return p


def sub_dir(*names):
    p = os.path.join(data_dir(), *names)
    os.makedirs(p, exist_ok=True)
    return p


DEFAULTS = {
    "update_repo": V.APP_REPO,
    "auto_check": True,
    "watch_fw": True,
    "silent": False,
    "translate": True,
    "fw_last_seen": "",
    "theme": "ocean",
}
_cfg_lock = threading.Lock()


def load_settings():
    path = os.path.join(data_dir(), "einstellungen.json")
    s = dict(DEFAULTS)
    try:
        with open(path, "r", encoding="utf-8") as f:
            s.update(json.load(f))
    except (OSError, ValueError):
        pass
    return s


def save_settings(new):
    with _cfg_lock:
        s = load_settings()
        for k, v in new.items():
            if k in DEFAULTS and isinstance(v, type(DEFAULTS[k])):
                s[k] = v
        if not valid_repo(s["update_repo"], allow_empty=True):
            raise ValueError("Repo bitte als Besitzer/Name eintragen, zum Beispiel meinname/rtl9210-studio.")
        with open(os.path.join(data_dir(), "einstellungen.json"), "w", encoding="utf-8") as f:
            json.dump(s, f, indent=2, ensure_ascii=False)
        return s


def valid_repo(r, allow_empty=False):
    if not r:
        return allow_empty
    return bool(re.fullmatch(r"[A-Za-z0-9_.-]{1,39}/[A-Za-z0-9_.-]{1,100}", r))


def log(msg):
    try:
        with open(os.path.join(data_dir(), "log.txt"), "a", encoding="utf-8") as f:
            f.write(datetime.now().strftime("%Y-%m-%d %H:%M:%S ") + msg + "\n")
    except OSError:
        pass


# ---------------------------------------------------------------- Bibliothek (Firmware, cfg, Dumps offline)
def lib_dir():
    """Ordner mit der mitgelieferten Kopie von firmware/, configure/ und dump/ (oder None)."""
    here = os.path.dirname(os.path.abspath(__file__))
    cands = [os.path.join(os.path.dirname(sys.executable), "library")] if getattr(sys, "frozen", False) else []
    cands += [os.path.join(os.path.dirname(here), "library"), os.path.join(data_dir(), "library")]
    for c in cands:
        if os.path.isdir(os.path.join(c, "firmware")):
            return c
    return None


def lib_file(folder, name):
    d = lib_dir()
    if not d:
        return None
    p = os.path.join(d, folder, safe_name(name))
    return p if os.path.isfile(p) else None


# ---------------------------------------------------------------- Netz
def http_get(url, timeout=25, accept=None):
    req = urllib.request.Request(url, headers={"User-Agent": UA, **({"Accept": accept} if accept else {})})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def http_json(url, timeout=25):
    return json.loads(http_get(url, timeout, "application/vnd.github+json").decode("utf-8"))


def download_file(url, dest, progress=None):
    """Lädt eine Datei mit Fortschritt. Nur https."""
    if not url.startswith("https://"):
        raise ValueError("Nur https-Downloads erlaubt.")
    tmp = dest + ".part"
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=40) as r, open(tmp, "wb") as f:
        total = int(r.headers.get("Content-Length") or 0)
        done = 0
        while True:
            chunk = r.read(256 * 1024)
            if not chunk:
                break
            f.write(chunk)
            done += len(chunk)
            if progress and total:
                progress(done / total)
    os.replace(tmp, dest)
    return dest


def net_err(e):
    """Verständliche deutsche Meldung für Netzfehler."""
    if isinstance(e, urllib.error.HTTPError):
        if e.code in (403, 429):
            return "GitHub lehnt die Abfrage ab (Fehler %d, vermutlich Abfragelimit). Bitte später erneut versuchen." % e.code
        if e.code == 404:
            return "Nicht gefunden (Fehler 404)."
        return "GitHub antwortet mit Fehler %d." % e.code
    if isinstance(e, urllib.error.URLError):
        return "Keine Verbindung zum Internet oder zu GitHub (%s)." % e.reason
    return str(e)


def raw_url(path):
    return "https://raw.githubusercontent.com/%s/%s/%s" % (
        V.FW_REPO, V.FW_BRANCH, urllib.parse.quote(path))


# ---------------------------------------------------------------- Aufträge im Hintergrund
JOBS = {}


def start_job(fn, *args):
    jid = uuid.uuid4().hex[:10]
    job = {"id": jid, "state": "läuft", "progress": 0.0, "log": [], "result": None}
    JOBS[jid] = job

    def say(msg, prog=None):
        job["log"].append(msg)
        if prog is not None:
            job["progress"] = prog
        log(msg)

    def run():
        try:
            job["result"] = fn(say, *args)
            job["state"] = "fertig"
            job["progress"] = 1.0
        except Exception as e:  # noqa
            job["state"] = "fehler"
            job["log"].append("Fehler: %s" % e)
            log("Job-Fehler: %r" % e)

    threading.Thread(target=run, daemon=True).start()
    return jid


# ---------------------------------------------------------------- Firmware- und cfg-Listen
def _index():
    try:
        with open(os.path.join(base_dir(), "data", "index.json"), "r", encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {"firmware": [], "configure": [], "dump": []}


def _cached_listing(folder):
    """Ordnerinhalt: erst mitgelieferte Bibliothek, sonst Repo (GitHub-API, 1 Stunde im Cache), sonst eingebauter Index."""
    d = lib_dir()
    if d and os.path.isdir(os.path.join(d, folder)):
        return sorted(os.listdir(os.path.join(d, folder))), "Bibliothek (offline)"
    cache = os.path.join(sub_dir("cache"), "liste_%s.json" % folder)
    try:
        if time.time() - os.path.getmtime(cache) < 3600:
            with open(cache, "r", encoding="utf-8") as f:
                return json.load(f), "cache"
    except (OSError, ValueError):
        pass
    try:
        url = "https://api.github.com/repos/%s/contents/%s?ref=%s" % (V.FW_REPO, folder, V.FW_BRANCH)
        names = [e["name"] for e in http_json(url) if e.get("type") == "file"]
        with open(cache, "w", encoding="utf-8") as f:
            json.dump(names, f)
        return names, "online"
    except Exception as e:  # noqa
        log("Repo-Liste offline: %r" % e)
        return _index().get(folder, []), "eingebaut"


CHIP_RULES = [
    (r"rtl9220VA", "RTL9220VA"),
    (r"rtl9210AB", "RTL9210A/B"),
    (r"rtl9210B", "RTL9210B"),
    (r"rtl9210C", "RTL9210C(N)"),
    (r"rtl9210A", "RTL9210A"),
    (r"rtl9210_", "RTL9210(A)"),
]


def vtuple(v):
    return tuple(int(x) for x in re.findall(r"\d+", v)[:4]) or (0,)


def parse_fw_name(name):
    chip = next((c for rx, c in CHIP_RULES if re.search(rx, name, re.I)), "unbekannt")
    m = re.search(r"(\d+\.\d+\.\d+(?:\.\d+)?)", name)
    ver = m.group(1) if m else "?"
    hint, level = "", "info"
    if ver.startswith("1.32.87") and chip.startswith("RTL9210B"):
        hint, level = "Instabil: USB-Aussetzer möglich, besser 1.33.44 oder neuer", "bad"
    elif chip.startswith("RTL9210B") and vtuple(ver) >= (1, 33, 44):
        hint, level = "empfohlen (ab 1.33.44)", "ok"
    elif chip.startswith("RTL9210B") and vtuple(ver) < (1, 33, 44):
        hint, level = "älter als das empfohlene Minimum 1.33.44", "warn"
    elif chip.startswith("RTL9210C") or chip.startswith("RTL9220"):
        hint, level = "für RTL9210C(N) und RTL9220VA", "info"
    elif chip.startswith("RTL9210"):
        hint, level = "ältere Reihe, nicht für RTL9210B", "warn"
    return {"file": name, "chip": chip, "version": ver, "hint": hint, "level": level}


def chip_family(text):
    """Chip-Familie aus Namen wie 'PROD_RTL9210C' oder 'RTL9210B' bestimmen."""
    t = (text or "").upper().replace(" ", "")
    if "9220" in t:
        return "RTL9220"
    if re.search(r"9210(C|VC)", t):
        return "RTL9210C(N)"
    if re.search(r"9210(B|VB|BPD)", t):
        return "RTL9210B"
    if "9210A" in t or "9210VA" in t:
        return "RTL9210A"
    if "9201" in t:
        return "RTL9201"
    if "9210" in t:
        return "RTL9210"
    return ""


_FIT = {
    "RTL9210B": ("RTL9210B", "RTL9210A/B"),
    "RTL9210C(N)": ("RTL9210C(N)",),
    "RTL9220": ("RTL9220VA",),
    "RTL9210A": ("RTL9210A", "RTL9210(A)", "RTL9210A/B"),
    "RTL9210": ("RTL9210A", "RTL9210(A)", "RTL9210A/B"),
}


def fw_fit(fw_chip, familie):
    """('ok'|'bad'|'unk', Text): passt diese Firmware zum erkannten Chip?"""
    if not familie or familie not in _FIT:
        return "unk", "Chip unbekannt, bitte selbst prüfen"
    if fw_chip in _FIT[familie]:
        return "ok", "passt zu deinem %s" % familie
    return "bad", "für %s, nicht für dein %s" % (fw_chip, familie)


def list_firmware(familie=None):
    names, src = _cached_listing("firmware")
    items = [parse_fw_name(n) for n in names if n.lower().endswith(".zip")]
    for i in items:
        i["fit"], i["fit_text"] = fw_fit(i["chip"], familie)
    best = [i for i in items if i["fit"] == "ok" and i["level"] != "bad"]
    best.sort(key=lambda i: vtuple(i["version"]), reverse=True)
    if best:
        best[0]["empfohlen"] = True
    order = ["RTL9210B", "RTL9210C(N)", "RTL9220VA", "RTL9210A/B", "RTL9210A", "RTL9210(A)"]
    items.sort(key=lambda i: (0 if i["fit"] == "ok" else 1, order.index(i["chip"]) if i["chip"] in order else 99,
                              tuple(-n for n in vtuple(i["version"]))))
    return {"quelle": src, "items": items, "familie": familie or ""}


def list_configs():
    names, src = _cached_listing("configure")
    names = sorted([n for n in names if n.lower().endswith(".cfg")], key=str.lower)
    return {"quelle": src, "items": names}


def list_repo_dumps():
    names, src = _cached_listing("dump")
    return {"quelle": src, "items": sorted(names, key=str.lower)}


def safe_name(name):
    """Dateiname ohne Pfad, nur harmlose Zeichen."""
    n = os.path.basename(name or "")
    if not n or n.startswith(".") or not re.fullmatch(r"[\w .()&+,'#@=\-]{1,150}", n):
        raise ValueError("Ungültiger Dateiname.")
    return n


# ---------------------------------------------------------------- cfg lesen / schreiben
CFG_LINE = re.compile(r"^\s*(;?)\s*([A-Z][A-Z0-9_]*)\s*=\s*(.*?)\s*$")


def parse_cfg(text):
    """Gibt Liste {key,value,active} aller (auch auskommentierter) Variablen zurück."""
    out, seen = [], set()
    for line in text.splitlines():
        m = CFG_LINE.match(line)
        if m and m.group(2) in de.CFG_VARS:
            key = m.group(2)
            active = m.group(1) == ""
            if key in seen and not active:
                continue
            seen.add(key)
            out.append({"key": key, "value": m.group(3), "active": active})
    return out


def apply_cfg(text, changes):
    """Setzt Werte und Aktiv-Status im Originaltext. Kommentare und Reihenfolge bleiben."""
    done = set()
    lines = text.split("\n")
    eol = "\r" if text.count("\r\n") else ""
    for i, line in enumerate(lines):
        m = CFG_LINE.match(line.rstrip("\r"))
        if m and m.group(2) in changes and m.group(2) not in done:
            c = changes[m.group(2)]
            done.add(m.group(2))
            val = c["value"] if c["value"] is not None else m.group(3)
            lines[i] = ("" if c["active"] else ";") + m.group(2) + " = " + val + eol
    add = [k + " = " + c["value"] + eol for k, c in changes.items() if k not in done and c["active"]]
    if add:
        while lines and lines[-1].strip() == "":
            lines.pop()
        lines += add + [""]
    return "\n".join(lines)


def check_value(key, value):
    value = value.strip()
    if "\n" in value or "\r" in value:
        raise ValueError("%s: Wert darf keinen Zeilenumbruch enthalten." % key)
    if key == "SERIAL":
        inner = value.strip('"')
        if not re.fullmatch(r"(0x)?[0-9A-Za-z]{1,12}", inner):
            raise ValueError("SERIAL: höchstens 12 Zeichen, nur Buchstaben und Ziffern.")
    elif key in ("MANUFACTURE", "PRODUCT", "SCSI_PRODUCT", "SCSI_VENDOR"):
        if not (len(value) >= 2 and value[0] == '"' and value[-1] == '"'):
            raise ValueError("%s: Text muss in Anführungszeichen stehen." % key)
    elif not re.fullmatch(r"(0x[0-9a-fA-F]+|\d+|([0-9a-fA-F]{2}( |$))+)", value):
        raise ValueError("%s: Wert muss eine Zahl wie 0x1 oder eine Bytefolge wie 02 01 07 sein." % key)


def load_cfg_text(name, translate=True):
    name = safe_name(name)
    local = os.path.join(sub_dir("configs"), name)
    if os.path.exists(local):
        with open(local, "r", encoding="utf-8", errors="replace") as f:
            text = f.read()
        src = "eigene Datei"
    elif lib_file("configure", name):
        with open(lib_file("configure", name), "r", encoding="utf-8", errors="replace") as f:
            text = f.read()
        src = "Bibliothek"
    else:
        try:
            text = http_get(raw_url("configure/" + name)).decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            raise ValueError("Konfiguration %s nicht gefunden (Fehler %d)." % (name, e.code))
        except urllib.error.URLError as e:
            raise ValueError("Keine Verbindung zum Repo: %s" % e.reason)
        src = "Repo"
    if translate:
        text = de.translate_cfg_comments(text)
    return text, src


def save_cfg(name, text):
    name = safe_name(name)
    if not name.lower().endswith(".cfg"):
        name += ".cfg"
    path = os.path.join(sub_dir("configs"), name)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text.replace("\r\n", "\n").replace("\n", "\r\n"))
    return path


# ---------------------------------------------------------------- Dumps
DUMP_VAR = re.compile(r"^([A-Z][A-Z0-9_]*)\s*:\s*(.*)$")


def dump_to_cfgs(text):
    """Wandelt einen Dump des Realtek-Werkzeugs in cfg-Texte um (wie tools/dump2cfg.py im Repo)."""
    result, cur, head = [], None, ""
    for line in text.splitlines():
        if line.startswith("Device"):
            if cur is not None:
                result.append((head, cur))
            parts = line.split(":", 2)
            head = parts[1].strip().strip("[]") if len(parts) > 1 else "Geraet"
            desc = parts[2].strip() if len(parts) > 2 else ""
            cur = ["; %s : %s" % (parts[1].strip() if len(parts) > 1 else "", desc)]
            continue
        m = DUMP_VAR.match(line.strip())
        if m and cur is not None and m.group(2).strip().strip('"') != "n/a":
            cur.append("%s = %s" % (m.group(1), m.group(2).strip()))
    if cur is not None:
        result.append((head, cur))
    return [(re.sub(r"[^\w.-]+", "_", h) or "Geraet", "\r\n".join(c) + "\r\n") for h, c in result]


def repo_dump_text(name):
    name = safe_name(name)
    p = lib_file("dump", name)
    if p:
        with open(p, "r", encoding="utf-8", errors="replace") as f:
            return f.read()
    try:
        return http_get(raw_url("dump/" + name)).decode("utf-8", "replace")
    except Exception as e:  # noqa
        raise ValueError(net_err(e))


def dump_serial(text):
    m = re.search(r"^SERIAL\s*:\s*(.+)$", text, re.M)
    return m.group(1).strip() if m else None


def save_dump(text, label=""):
    label = re.sub(r"[^\w-]+", "_", label)[:40] or "Gerät"
    name = "%s_%s.txt" % (datetime.now().strftime("%Y-%m-%d_%H%M%S"), label)
    path = os.path.join(sub_dir("dumps"), name)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    return name


def list_dumps():
    d = sub_dir("dumps")
    return sorted(os.listdir(d), reverse=True)


# ---------------------------------------------------------------- Geräte
KNOWN_PID = {"9210": "RTL9210", "9201": "RTL9201", "9220": "RTL9220", "9200": "RTL9200", "9211": "RTL9210"}


def _oem():
    """Zeichensatz der Windows-Konsole (Umlaute in pnputil/PowerShell-Ausgaben)."""
    if IS_WIN:
        try:
            import ctypes
            return "cp%d" % ctypes.windll.kernel32.GetOEMCP()
        except Exception:  # noqa
            return "cp850"
    return "utf-8"


def _run(cmd, timeout=20):
    try:
        p = subprocess.run(cmd, capture_output=True, timeout=timeout, creationflags=NO_WINDOW)
    except FileNotFoundError:
        return "", "Programm nicht gefunden: %s" % cmd[0], 127
    enc = _oem()
    return p.stdout.decode(enc, "replace"), p.stderr.decode(enc, "replace"), p.returncode


def scan_devices():
    devs = []
    try:
        if IS_WIN:
            ps = ("Get-PnpDevice -PresentOnly | Where-Object { $_.InstanceId -like 'USB\\VID_0BDA&PID_92*' -or "
                  "(($_.InstanceId -like 'USBSTOR*' -or $_.InstanceId -like 'SCSI\\DISK*') -and "
                  "($_.InstanceId -match 'REALTEK|RTL92' -or $_.FriendlyName -like '*Realtek*')) } | "
                  "Select-Object FriendlyName,InstanceId,Status,Class | ConvertTo-Json -Compress")
            out, _, _ = _run(["powershell", "-NoProfile", "-NonInteractive", "-Command", ps])
            data = json.loads(out) if out.strip() else []
            data = data if isinstance(data, list) else [data]
            for d in data:
                m = re.search(r"VID_([0-9A-F]{4})&PID_([0-9A-F]{4})(?:\\(.+))?", d.get("InstanceId", ""), re.I)
                iid = d.get("InstanceId", "")
                if not m:
                    pm = re.search(r"PROD_(RTL\d{4}[A-Z]*)\\([^\\]+)", iid, re.I)
                    devs.append({"vid": "0bda", "pid": "", "chip": pm.group(1).upper() if pm else "Realtek",
                                 "name": d.get("FriendlyName") or "Realtek-Gerät", "familie": chip_family(pm.group(1) if pm else iid),
                                 "serial": (pm.group(2).rstrip("&0") if pm else ""),
                                 "status": d.get("Status") or "", "id": iid})
                    continue
                if m:
                    pid = m.group(2).lower()
                    devs.append({"vid": m.group(1).lower(), "pid": pid, "chip": KNOWN_PID.get(pid, "Realtek"),
                                 "familie": chip_family(KNOWN_PID.get(pid, "")),
                                 "name": d.get("FriendlyName") or "Realtek-Gerät", "serial": m.group(3) or "",
                                 "status": d.get("Status") or "", "id": d.get("InstanceId")})
        else:
            out, _, _ = _run(["lsusb"])
            for line in out.splitlines():
                m = re.search(r"ID 0bda:(92[0-9a-f]{2})\s*(.*)", line, re.I)
                if m:
                    pid = m.group(1).lower()
                    devs.append({"vid": "0bda", "pid": pid, "chip": KNOWN_PID.get(pid, "Realtek"),
                                 "familie": chip_family(KNOWN_PID.get(pid, "")),
                                 "name": m.group(2) or "Realtek-Gerät", "serial": "", "status": "OK", "id": ""})
    except Exception as e:  # noqa
        log("Gerätesuche: %r" % e)
        return {"ok": False, "devices": [], "meldung": "Gerätesuche nicht möglich: %s" % e}
    return {"ok": True, "devices": devs, "meldung": ""}


# ---------------------------------------------------------------- Flash vorbereiten
def _safe_extract(zpath, dest):
    root = os.path.realpath(dest)
    with zipfile.ZipFile(zpath) as z:
        for info in z.infolist():
            target = os.path.realpath(os.path.join(dest, info.filename))
            if not (target == root or target.startswith(root + os.sep)):
                raise ValueError("Unsicheres Archiv: " + info.filename)
        z.extractall(dest)


def prepare_flash(say, fw_file, cfg_name, serial, comment_ips, translate):
    fw_file = safe_name(fw_file)
    if not fw_file.lower().endswith(".zip"):
        raise ValueError("Firmware muss ein ZIP sein.")
    info = parse_fw_name(fw_file)
    say("Firmware %s wird bereitgestellt ..." % info["version"], 0.02)
    zdir = sub_dir("firmware")
    zpath = lib_file("firmware", fw_file) or os.path.join(zdir, fw_file)
    if not os.path.exists(zpath):
        download_file(raw_url("firmware/" + fw_file), zpath, lambda p: say("Download %d %%" % (p * 100), 0.02 + p * 0.55))
    say("Entpacke Archiv ...", 0.6)
    work = os.path.join(sub_dir("work"), re.sub(r"[^\w.-]+", "_", fw_file[:-4]))
    if os.path.isdir(work):
        shutil.rmtree(work)
    os.makedirs(work)
    _safe_extract(zpath, work)
    tool = None
    for root, _, files in os.walk(work):
        for f in files:
            if f.lower().startswith("uthsb_mptool") and f.lower().endswith(".exe"):
                tool = os.path.join(root, f)
    if not tool:
        raise ValueError("Im Archiv wurde kein UTHSB_MPtool gefunden.")
    tdir = os.path.dirname(tool)
    say("Werkzeug: " + os.path.basename(tool), 0.7)

    if cfg_name:
        text, _ = load_cfg_text(cfg_name, translate=False)
        if serial:
            if not serial.startswith('"'):
                serial = '"%s"' % serial
            text = apply_cfg(text, {"SERIAL": {"active": True, "value": serial}})
            say("SERIAL aus deinem Dump übernommen.", 0.75)
        if comment_ips:
            text = apply_cfg(text, {"DISK_IPS_THRES": {"active": False, "value": None}}) if "DISK_IPS_THRES" in text else text
            say("DISK_IPS_THRES auskommentiert.", 0.8)
        cdir = os.path.join(tdir, "configure")
        os.makedirs(cdir, exist_ok=True)
        cname = safe_name(cfg_name)
        with open(os.path.join(cdir, cname), "w", encoding="utf-8", newline="") as f:
            f.write(text.replace("\r\n", "\n").replace("\n", "\r\n"))
        say("Konfiguration %s abgelegt." % cname, 0.85)
        # INI des Werkzeugs: richtige cfg und neueste Firmware vorwählen
        for ini in [x for x in os.listdir(tdir) if x.lower().endswith(".ini")]:
            p = os.path.join(tdir, ini)
            body = open(p, "r", encoding="utf-8", errors="replace").read()
            body = re.sub(r"(?m)^CfgSel=.*$", "CfgSel=configure/" + cname, body)
            bins = [b for b in os.listdir(os.path.join(tdir, "gdfw"))] if os.path.isdir(os.path.join(tdir, "gdfw")) else []
            fwb = [b for b in bins if b.lower().endswith(".bin") and "_gd_" not in b.lower()]
            if fwb:
                best = max(fwb, key=vtuple)
                body = re.sub(r"(?m)^FwFlashBinSel=.*$", "FwFlashBinSel=gdfw/" + best, body)
                say("Firmware-Datei vorgewählt: " + best, 0.9)
            open(p, "w", encoding="utf-8").write(body)
    say("Bereit. Du kannst das Realtek-Werkzeug jetzt starten.", 1.0)
    return {"tool": tool, "dir": tdir, "version": info["version"], "level": info["level"]}


def launch_tool(path):
    if not IS_WIN:
        raise RuntimeError("Das Realtek-Werkzeug läuft nur unter Windows.")
    path = os.path.realpath(path)
    work = os.path.realpath(sub_dir("work"))
    if not path.startswith(work + os.sep) or not path.lower().endswith(".exe"):
        raise ValueError("Nur Werkzeuge aus dem eigenen Arbeitsordner werden gestartet.")
    subprocess.Popen([path], cwd=os.path.dirname(path))
    return True


def open_folder(path):
    path = os.path.realpath(path)
    if not path.startswith(os.path.realpath(data_dir())):
        raise ValueError("Nur Ordner des Programms.")
    if IS_WIN:
        os.startfile(path)  # noqa
    elif platform.system() == "Darwin":
        subprocess.Popen(["open", path])
    else:
        subprocess.Popen(["xdg-open", path])


# ---------------------------------------------------------------- Linux TRIM
def trim_rule(product):
    product = (product or "").strip()
    if not re.fullmatch(r"[A-Za-z0-9 ._-]{1,40}", product):
        raise ValueError("iProduct darf nur Buchstaben, Ziffern, Leerzeichen, Punkt, Unter- und Bindestrich enthalten.")
    return ('ACTION=="add|change", ATTRS{product}=="%s", SUBSYSTEM=="scsi_disk", '
            'ATTR{provisioning_mode}="unmap"\n' % product)


TRIM_FILE = "/etc/udev/rules.d/10-usb-trim.rules"


def trim_apply(product):
    if IS_WIN:
        raise RuntimeError("TRIM-Regeln gibt es nur unter Linux.")
    if hasattr(os, "geteuid") and os.geteuid() != 0:
        raise PermissionError("Dafür sind Root-Rechte nötig. Kopiere die Regel und lege sie als root an.")
    with open(TRIM_FILE, "w", encoding="utf-8") as f:
        f.write(trim_rule(product))
    _run(["udevadm", "control", "--reload-rules"])
    _run(["udevadm", "trigger"])
    return "Regel in %s gespeichert und geladen." % TRIM_FILE


def trim_check():
    if IS_WIN:
        return "Nur unter Linux verfügbar."
    out, err, rc = _run(["lsblk", "-D"])
    return out or err


def lsusb_products():
    """iProduct-Werte der Realtek-Geräte (Linux), um die Eingabe vorzubelegen."""
    if IS_WIN:
        return []
    out, _, _ = _run(["lsusb", "-d", "0bda:", "-v"], 30)
    return sorted(set(re.findall(r"iProduct\s+\d+\s+(.+)", out)))


# ---------------------------------------------------------------- Treiber (Windows)
def driver_status():
    if not IS_WIN:
        return {"ok": False, "meldung": "Treiberprüfung gibt es nur unter Windows. Unter Linux ist der Kernel-Treiber (uas / usb-storage) zuständig.", "items": []}
    ps = ("Get-PnpDevice -PresentOnly | Where-Object { $_.InstanceId -like 'USB\\VID_0BDA&PID_92*' -or "
          "($_.InstanceId -like 'USBSTOR*' -and $_.FriendlyName -like '*Realtek*') } | "
          "ForEach-Object { $s=(Get-PnpDeviceProperty -InstanceId $_.InstanceId -KeyName 'DEVPKEY_Device_Service' -ErrorAction SilentlyContinue).Data; "
          "[pscustomobject]@{Name=$_.FriendlyName;Id=$_.InstanceId;Status=$_.Status;Class=$_.Class;Service=$s} } | ConvertTo-Json -Compress")
    out, err, _ = _run(["powershell", "-NoProfile", "-NonInteractive", "-Command", ps], 40)
    data = json.loads(out) if out.strip() else []
    data = data if isinstance(data, list) else [data]
    return {"ok": True, "items": data,
            "meldung": "" if data else "Kein Realtek-Gerät gefunden. Gehäuse anschließen und erneut prüfen."}


def driver_repair(instance_id=None):
    if not IS_WIN:
        raise RuntimeError("Nur unter Windows.")
    if not is_admin():
        raise PermissionError("Dafür brauchst du Administratorrechte. Klicke auf „Als Administrator neu starten“.")
    cmds = []
    if instance_id:
        if not re.fullmatch(r"[A-Za-z0-9_&\\.\-{}]+", instance_id):
            raise ValueError("Ungültige Geräte-ID.")
        cmds.append(["pnputil", "/restart-device", instance_id])
    cmds.append(["pnputil", "/scan-devices"])
    lines, denied = [], False
    for c in cmds:
        out, err, rc = _run(c, 60)
        text = (out + err).strip()
        if rc == 5 or re.search(r"Zugriff verweigert|Access is denied", text, re.I):
            denied = True
        lines.append("%s -> Code %d\n%s" % (" ".join(c), rc, text))
    if denied:
        raise PermissionError("Windows verweigert den Zugriff. Starte das Programm als Administrator.\n" + "\n".join(lines))
    return "\n".join(lines)


def relaunch_admin():
    """Startet das Programm mit Administratorrechten neu (Windows fragt nach) und beendet dieses."""
    if not IS_WIN:
        raise RuntimeError("Nur unter Windows.")
    import ctypes
    if getattr(sys, "frozen", False):
        exe, params = sys.executable, "--elevated"
    else:
        exe, params = sys.executable, '"%s" --elevated' % os.path.abspath(sys.argv[0])
    r = ctypes.windll.shell32.ShellExecuteW(None, "runas", exe, params, None, 1)
    if r <= 32:
        raise RuntimeError("Der Neustart als Administrator wurde abgebrochen.")
    threading.Timer(1.0, lambda: os._exit(0)).start()


# ---------------------------------------------------------------- Updates
def _fetch_release(repo):
    return http_json("https://api.github.com/repos/%s/releases/latest" % repo)


def check_app_update():
    s = load_settings()
    repo = s["update_repo"]
    if not repo:
        return {"state": "kein_repo", "current": V.VERSION,
                "meldung": "Noch kein Repo für Programm-Updates eingetragen."}
    try:
        rel = _fetch_release(repo)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return {"state": "keine_releases", "current": V.VERSION, "repo": repo,
                    "meldung": "Im Repo %s gibt es noch kein Release." % repo}
        return {"state": "fehler", "current": V.VERSION, "meldung": net_err(e)}
    except Exception as e:  # noqa
        return {"state": "fehler", "current": V.VERSION, "meldung": net_err(e)}
    tag = rel.get("tag_name", "")
    newer = vtuple(tag.lstrip("vV")) > vtuple(V.VERSION)
    assets = rel.get("assets", [])
    # Schlanke Update-Datei (ohne Bibliothek) hat Vorrang, sonst die Setup-Datei
    asset = (next((a for a in assets if re.search(r"update.*\.exe$", a["name"], re.I)), None)
             or next((a for a in assets if re.search(r"setup.*\.exe$", a["name"], re.I)), None))
    return {"state": "neu" if newer else "aktuell", "current": V.VERSION, "latest": tag.lstrip("vV"),
            "repo": repo, "notes": (rel.get("body") or "")[:1500], "page": rel.get("html_url"),
            "asset": asset["browser_download_url"] if asset else None,
            "asset_name": asset["name"] if asset else None,
            "sha": next((a["browser_download_url"] for a in rel.get("assets", [])
                         if asset and a["name"] == asset["name"] + ".sha256"), None),
            "meldung": ""}


def check_fw_repo():
    """Meldet Neuerungen im Firmware-Repo: erst Release, sonst letzter Commit im Ordner firmware."""
    s = load_settings()
    try:
        try:
            rel = _fetch_release(V.FW_REPO)
            marker = "release:" + rel.get("tag_name", "")
            text = "Neues Release %s im Repo %s" % (rel.get("tag_name"), V.FW_REPO)
        except urllib.error.HTTPError as e:
            if e.code != 404:
                raise
            c = http_json("https://api.github.com/repos/%s/commits?path=firmware&per_page=1&sha=%s" % (V.FW_REPO, V.FW_BRANCH))[0]
            marker = "commit:" + c["sha"]
            text = "Neue Firmware-Änderung im Repo (%s)" % c["commit"]["committer"]["date"][:10]
    except Exception as e:  # noqa
        return {"state": "fehler", "meldung": net_err(e)}
    first = not s["fw_last_seen"]
    changed = (not first) and marker != s["fw_last_seen"]
    return {"state": "neu" if changed else "aktuell", "marker": marker, "meldung": text if changed else "Keine Neuerungen."}


def mark_fw_seen(marker):
    save_settings({"fw_last_seen": marker})


UPDATE_STATE = {"app": None, "fw": None, "zeit": 0}


def background_check():
    s = load_settings()
    UPDATE_STATE["app"] = check_app_update()
    UPDATE_STATE["fw"] = check_fw_repo() if s["watch_fw"] else None
    UPDATE_STATE["zeit"] = time.time()
    fw = UPDATE_STATE["fw"]
    if fw and fw.get("marker") and not s["fw_last_seen"]:
        mark_fw_seen(fw["marker"])  # erster Lauf: Stand merken


def install_app_update(say, asset_url, sha_url, silent):
    host = urllib.parse.urlparse(asset_url).hostname or ""
    if not (host.endswith("github.com") or host.endswith("githubusercontent.com")):
        raise ValueError("Update-Quelle ist kein GitHub-Server.")
    dest = os.path.join(sub_dir("update"), os.path.basename(urllib.parse.urlparse(asset_url).path))
    say("Lade Update ...", 0.05)
    download_file(asset_url, dest, lambda p: say("Download %d %%" % (p * 100), 0.05 + p * 0.8))
    if sha_url:
        want = http_get(sha_url).decode().split()[0].lower()
        h = hashlib.sha256(open(dest, "rb").read()).hexdigest()
        if h != want:
            os.remove(dest)
            raise ValueError("Prüfsumme stimmt nicht. Update abgebrochen.")
        say("Prüfsumme in Ordnung.", 0.9)
    else:
        say("Hinweis: Das Release enthält keine .sha256-Datei.", 0.9)
    if not IS_WIN:
        return {"datei": dest, "gestartet": False, "meldung": "Heruntergeladen. Installation nur unter Windows."}
    args = [dest, "/CLOSEAPPLICATIONS", "/RESTARTAPPLICATIONS"]
    args += ["/SILENT"] if silent else []
    subprocess.Popen(args, close_fds=True)
    say("Installer gestartet. Das Programm schließt sich jetzt.", 1.0)
    threading.Timer(2.0, lambda: os._exit(0)).start()
    return {"datei": dest, "gestartet": True}


# ---------------------------------------------------------------- Dokumentation
def read_doc(name):
    p = os.path.join(base_dir(), "docs", name)
    with open(p, "r", encoding="utf-8") as f:
        return f.read()


# ---------------------------------------------------------------- Systemprüfung beim Start
WEBVIEW2_KEY = r"SOFTWARE\Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}"
WEBVIEW2_URL = "https://go.microsoft.com/fwlink/p/?LinkId=2124703"


def webview2_installed():
    if not IS_WIN:
        return True
    try:
        import winreg
        for root, flag in ((winreg.HKEY_LOCAL_MACHINE, winreg.KEY_WOW64_32KEY), (winreg.HKEY_LOCAL_MACHINE, winreg.KEY_WOW64_64KEY),
                           (winreg.HKEY_CURRENT_USER, 0)):
            try:
                with winreg.OpenKey(root, WEBVIEW2_KEY, 0, winreg.KEY_READ | flag) as k:
                    v = winreg.QueryValueEx(k, "pv")[0]
                    if v and v != "0.0.0.0":
                        return True
            except OSError:
                continue
    except Exception:  # noqa
        pass
    return False


def is_admin():
    try:
        if IS_WIN:
            import ctypes
            return bool(ctypes.windll.shell32.IsUserAnAdmin())
        return os.geteuid() == 0
    except Exception:  # noqa
        return False


def _online(host="api.github.com", port=443, timeout=3):
    import socket
    try:
        socket.create_connection((host, port), timeout).close()
        return True
    except OSError:
        return False


def system_check():
    """Prüft, ob alles Nötige vorhanden ist. Jeder Eintrag: id, name, level (ok|warn|bad), detail, fix (oder None)."""
    out = []

    def add(i, name, level, detail, fix=None):
        out.append({"id": i, "name": name, "level": level, "detail": detail, "fix": fix})

    # Programmdateien
    web = os.path.join(base_dir(), "web")
    miss = [f for f in ("index.html", "app.js", "fonts.css") if not os.path.isfile(os.path.join(web, f))]
    miss += [f for f in ("Anleitung.md", "README_Repo_de.md") if not os.path.isfile(os.path.join(base_dir(), "docs", f))]
    if miss:
        add("dateien", "Programmdateien", "bad", "Es fehlen: %s. Bitte das Programm neu installieren." % ", ".join(miss))
    else:
        add("dateien", "Programmdateien", "ok", "vollständig")

    # Datenordner und Platz
    try:
        t = os.path.join(data_dir(), ".test")
        open(t, "w").close()
        os.remove(t)
        free = shutil.disk_usage(data_dir()).free / 1024 ** 3
        if free < 1.5:
            add("platz", "Datenordner", "warn", "Nur %.1f GB frei. Firmware-Archive und Werkzeuge brauchen Platz." % free, "ordner")
        else:
            add("platz", "Datenordner", "ok", "beschreibbar, %.0f GB frei" % free)
    except OSError as e:
        add("platz", "Datenordner", "bad", "Nicht beschreibbar: %s" % e, "ordner")

    # Fensterkomponente
    if IS_WIN:
        if webview2_installed():
            add("webview2", "Fensterkomponente (WebView2)", "ok", "installiert")
        else:
            add("webview2", "Fensterkomponente (WebView2)", "bad",
                "Fehlt. Ohne sie öffnet sich die Oberfläche nur im Browser.", "webview2")
    elif not getattr(sys, "frozen", False):
        try:
            import webview  # noqa
            add("webview2", "Fenstermodul (pywebview)", "ok", "installiert")
        except Exception:  # noqa
            add("webview2", "Fenstermodul (pywebview)", "warn", "Fehlt (pip install pywebview). Es läuft ersatzweise im Browser.")

    # Systemwerkzeuge
    if IS_WIN:
        miss = [n for n in ("powershell", "pnputil") if not shutil.which(n)]
        if miss:
            add("system", "Windows-Werkzeuge", "bad", "Nicht gefunden: %s. Gerätesuche und Treiberprüfung gehen nicht." % ", ".join(miss))
        else:
            add("system", "Windows-Werkzeuge", "ok", "PowerShell und pnputil vorhanden")
        add("admin", "Administratorrechte", "ok" if is_admin() else "warn",
            "ja" if is_admin() else "Nein. Nur für Treiberreparatur nötig: Programm per Rechtsklick als Administrator starten.")
    else:
        miss = [n for n in ("lsusb", "lsblk", "udevadm") if not shutil.which(n)]
        add("system", "Linux-Werkzeuge", "warn" if miss else "ok",
            ("Nicht gefunden: %s (Paket usbutils bzw. util-linux/udev)." % ", ".join(miss)) if miss else "lsusb, lsblk und udevadm vorhanden")

    # Bibliothek und Internet
    lib = lib_dir()
    online = _online()
    n_fw = len([f for f in os.listdir(os.path.join(lib, "firmware")) if f.lower().endswith(".zip")]) if lib else 0
    if lib and n_fw:
        add("bibliothek", "Firmware-Bibliothek", "ok", "%d Firmware-Archive offline vorhanden" % n_fw)
    elif online:
        add("bibliothek", "Firmware-Bibliothek", "warn", "Nicht mitinstalliert. Firmware wird bei Bedarf aus dem Internet geladen. Der vollständige Installer enthält alles.")
    else:
        add("bibliothek", "Firmware-Bibliothek", "bad", "Nicht vorhanden und kein Internet. Bitte den vollständigen Installer (Setup) verwenden.")
    add("internet", "Internetverbindung", "ok" if online else "warn",
        "GitHub erreichbar" if online else "Keine Verbindung. Updates und Online-Downloads gehen nicht, die mitgelieferte Bibliothek schon.")
    return out


SYSTEM_STATE = {"items": None, "zeit": 0}


def run_system_check():
    SYSTEM_STATE["items"] = system_check()
    SYSTEM_STATE["zeit"] = time.time()
    for it in SYSTEM_STATE["items"]:
        if it["level"] != "ok":
            log("Systemprüfung %s: %s - %s" % (it["level"], it["name"], it["detail"]))
    return SYSTEM_STATE["items"]


def fix_webview2(say):
    """Lädt den kleinen Microsoft-Einrichter für WebView2 und führt ihn still aus."""
    if not IS_WIN:
        raise RuntimeError("Nur unter Windows.")
    dest = os.path.join(sub_dir("update"), "MicrosoftEdgeWebview2Setup.exe")
    say("Lade den WebView2-Einrichter ...", 0.1)
    download_file(WEBVIEW2_URL, dest, lambda p: say("Download %d %%" % (p * 100), 0.1 + p * 0.5))
    if os.path.getsize(dest) < 500000:
        raise ValueError("Download unvollständig.")
    say("Richte WebView2 ein (das dauert etwa eine Minute) ...", 0.7)
    rc = subprocess.run([dest, "/silent", "/install"], timeout=600, creationflags=NO_WINDOW).returncode
    if not webview2_installed():
        raise RuntimeError("Einrichtung beendet (Code %s), WebView2 ist aber nicht erkannt. Bitte neu starten oder als Administrator versuchen." % rc)
    say("Fertig. Starte das Programm neu, dann öffnet sich das eigene Fenster.", 1.0)
    return {"ok": True}
