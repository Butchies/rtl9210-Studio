# -*- coding: utf-8 -*-
"""Lokaler Webserver mit der Oberfläche von RTL9210 Studio. Hört nur auf 127.0.0.1."""
import json
import mimetypes

mimetypes.add_type("font/woff2", ".woff2")
import os
import secrets
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

import core
import de
import version as V

TOKEN = secrets.token_urlsafe(24)
STATE = {"last_ping": 0.0, "pinged": False}
WEB = os.path.join(core.base_dir(), "web")
MAX_BODY = 5 * 1024 * 1024


class Handler(BaseHTTPRequestHandler):
    server_version = "RTL9210Studio"

    def log_message(self, fmt, *a):  # kein Konsolenlärm
        pass

    # ---- Hilfen
    def _host_ok(self):
        host = (self.headers.get("Host") or "").split(":")[0]
        return host in ("127.0.0.1", "localhost")

    def _json(self, obj, code=200):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _err(self, msg, code=400):
        self._json({"ok": False, "fehler": str(msg)}, code)

    def _body(self):
        n = int(self.headers.get("Content-Length") or 0)
        if n > MAX_BODY:
            raise ValueError("Anfrage zu groß.")
        raw = self.rfile.read(n) if n else b"{}"
        return json.loads(raw.decode("utf-8") or "{}")

    # ---- GET
    def do_GET(self):
        if not self._host_ok():
            return self._err("Host nicht erlaubt.", 403)
        u = urlparse(self.path)
        q = {k: v[0] for k, v in parse_qs(u.query).items()}
        if u.path.startswith("/api/"):
            try:
                return self._api_get(u.path, q)
            except Exception as e:  # noqa
                core.log("GET %s: %r" % (u.path, e))
                return self._err(e, 500)
        return self._static(u.path)

    def _static(self, path):
        path = "/index.html" if path in ("/", "") else path
        full = os.path.realpath(os.path.join(WEB, path.lstrip("/")))
        if not full.startswith(os.path.realpath(WEB) + os.sep) or not os.path.isfile(full):
            return self._err("Nicht gefunden.", 404)
        data = open(full, "rb").read()
        if path == "/index.html":
            data = data.replace(b"__TOKEN__", TOKEN.encode()).replace(b"__VERSION__", V.VERSION.encode())
        self.send_response(200)
        self.send_header("Content-Type", (mimetypes.guess_type(full)[0] or "application/octet-stream") + "; charset=utf-8"
                         if full.endswith((".html", ".js", ".css")) else (mimetypes.guess_type(full)[0] or "application/octet-stream"))
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(data)

    def _api_get(self, p, q):
        if p == "/api/ping":
            STATE["last_ping"], STATE["pinged"] = time.time(), True
            return self._json({"ok": True, "app": V.APP_ID, "version": V.VERSION})
        if p == "/api/info":
            return self._json({"ok": True, "version": V.VERSION, "windows": core.IS_WIN, "daten": core.data_dir(),
                               "fw_repo": V.FW_REPO, "settings": core.load_settings(),
                               "bibliothek": bool(core.lib_dir()), "admin": core.is_admin()})
        if p == "/api/devices":
            return self._json(core.scan_devices())
        if p == "/api/firmware":
            return self._json({"ok": True, **core.list_firmware(core.chip_family(q.get("familie", "")))})
        if p == "/api/configs":
            return self._json({"ok": True, **core.list_configs()})
        if p == "/api/repo/dumps":
            return self._json({"ok": True, **core.list_repo_dumps()})
        if p == "/api/cfg/vars":
            return self._json({"ok": True, "vars": {k: {"beispiel": v[0], "text": v[1]} for k, v in de.CFG_VARS.items()}})
        if p == "/api/cfg/load":
            s = core.load_settings()
            text, src = core.load_cfg_text(q.get("name", ""), s["translate"])
            return self._json({"ok": True, "text": text, "quelle": src, "vars": core.parse_cfg(text)})
        if p == "/api/cfg/own":
            return self._json({"ok": True, "items": sorted(os.listdir(core.sub_dir("configs")))})
        if p == "/api/dump/list":
            return self._json({"ok": True, "items": core.list_dumps()})
        if p == "/api/dump/get":
            name = core.safe_name(q.get("name", ""))
            with open(os.path.join(core.sub_dir("dumps"), name), "r", encoding="utf-8", errors="replace") as f:
                text = f.read()
            return self._json({"ok": True, "text": text, "serial": core.dump_serial(text)})
        if p == "/api/trim/rule":
            return self._json({"ok": True, "rule": core.trim_rule(q.get("product", "")), "datei": core.TRIM_FILE,
                               "linux": not core.IS_WIN, "vorschlaege": core.lsusb_products()})
        if p == "/api/trim/check":
            return self._json({"ok": True, "text": core.trim_check()})
        if p == "/api/drivers":
            return self._json({"ok": True, **core.driver_status()})
        if p == "/api/system":
            if core.SYSTEM_STATE["items"] is None:
                core.run_system_check()
            return self._json({"ok": True, "items": core.SYSTEM_STATE["items"], "zeit": core.SYSTEM_STATE["zeit"]})
        if p == "/api/updates/state":
            return self._json({"ok": True, **core.UPDATE_STATE})
        if p == "/api/job":
            j = core.JOBS.get(q.get("id", ""))
            return self._json({"ok": True, "job": j} if j else {"ok": False, "fehler": "Auftrag unbekannt."})
        if p == "/api/docs/readme":
            return self._json({"ok": True, "text": core.read_doc("README_Repo_de.md")})
        if p == "/api/docs/manual":
            return self._json({"ok": True, "text": core.read_doc("Anleitung.md")})
        return self._err("Unbekannte Funktion.", 404)

    # ---- POST
    def do_POST(self):
        if not self._host_ok():
            return self._err("Host nicht erlaubt.", 403)
        if self.headers.get("X-RTL-Token") != TOKEN:
            return self._err("Sitzung ungültig. Seite neu laden.", 403)
        try:
            b = self._body()
            return self._api_post(urlparse(self.path).path, b)
        except PermissionError as e:
            return self._err(e, 403)
        except Exception as e:  # noqa
            core.log("POST %s: %r" % (self.path, e))
            return self._err(e, 400)

    def _api_post(self, p, b):
        if p == "/api/settings":
            return self._json({"ok": True, "settings": core.save_settings(b)})
        if p == "/api/cfg/apply":
            text = b.get("text", "")
            changes = {}
            for it in b.get("vars", []):
                k = it["key"]
                if k not in de.CFG_VARS:
                    raise ValueError("Unbekannte Variable " + k)
                if it["active"]:
                    core.check_value(k, it["value"])
                changes[k] = {"active": bool(it["active"]), "value": it["value"].strip()}
            return self._json({"ok": True, "text": core.apply_cfg(text, changes)})
        if p == "/api/cfg/save":
            path = core.save_cfg(b.get("name", ""), b.get("text", ""))
            return self._json({"ok": True, "pfad": path})
        if p == "/api/dump/import":
            text = b.get("text", "")
            if "Device" not in text or ":" not in text:
                raise ValueError("Das sieht nicht nach einem Dump des Realtek-Werkzeugs aus.")
            name = core.save_dump(text, b.get("label", ""))
            return self._json({"ok": True, "name": name, "serial": core.dump_serial(text)})
        if p == "/api/dump/tocfg":
            name = core.safe_name(b.get("name", ""))
            with open(os.path.join(core.sub_dir("dumps"), name), "r", encoding="utf-8", errors="replace") as f:
                res = core.dump_to_cfgs(f.read())
            import re as _re
            base = _re.sub(r"^\d{4}-\d\d-\d\d_\d{6}_", "", name.rsplit(".", 1)[0]) or "Gerät"
            saved = [os.path.basename(core.save_cfg(base + ("" if len(res) == 1 else "_%d" % (i + 1)) + ".cfg", t))
                     for i, (h, t) in enumerate(res)]
            return self._json({"ok": True, "gespeichert": saved})
        if p == "/api/repo/dump/tocfg":
            res = core.dump_to_cfgs(core.repo_dump_text(b.get("name", "")))
            base = os.path.splitext(core.safe_name(b.get("name", "")))[0]
            saved = [os.path.basename(core.save_cfg(base + ("" if len(res) == 1 else "_%d" % (i + 1)) + ".cfg", t))
                     for i, (h, t) in enumerate(res)]
            return self._json({"ok": True, "gespeichert": saved})
        if p == "/api/flash/prepare":
            if not b.get("backup_ok"):
                raise ValueError("Bitte zuerst bestätigen, dass die Konfiguration gesichert ist.")
            fw = b.get("firmware", "")
            fit, ftxt = core.fw_fit(core.parse_fw_name(fw)["chip"], core.chip_family(b.get("familie", "")))
            if fit == "bad" and not b.get("force_chip"):
                raise ValueError("Diese Firmware passt nicht zu deinem Chip (%s). Wähle eine passende oder bestätige ausdrücklich." % ftxt)
            if "1.32.87" in fw and not b.get("force"):
                raise ValueError("Diese Firmware 1.32.87 ist laut Repo instabil. Wähle 1.33.44 oder neuer.")
            jid = core.start_job(core.prepare_flash, fw, b.get("cfg", ""), b.get("serial", ""),
                                 bool(b.get("comment_ips", True)), bool(b.get("translate", True)))
            return self._json({"ok": True, "job": jid})
        if p == "/api/flash/launch":
            core.launch_tool(b.get("tool", ""))
            return self._json({"ok": True})
        if p == "/api/folder/open":
            core.open_folder(b.get("pfad", "") or core.data_dir())
            return self._json({"ok": True})
        if p == "/api/trim/apply":
            return self._json({"ok": True, "meldung": core.trim_apply(b.get("product", ""))})
        if p == "/api/drivers/repair":
            return self._json({"ok": True, "text": core.driver_repair(b.get("id"))})
        if p == "/api/updates/check":
            core.background_check()
            return self._json({"ok": True, **core.UPDATE_STATE})
        if p == "/api/updates/fwseen":
            fw = core.UPDATE_STATE.get("fw") or {}
            if fw.get("marker"):
                core.mark_fw_seen(fw["marker"])
            return self._json({"ok": True})
        if p == "/api/updates/install":
            st = core.UPDATE_STATE.get("app") or {}
            if st.get("state") != "neu" or not st.get("asset"):
                raise ValueError("Es gibt kein installierbares Update.")
            s = core.load_settings()
            jid = core.start_job(core.install_app_update, st["asset"], st.get("sha"), bool(s["silent"]))
            return self._json({"ok": True, "job": jid})
        if p == "/api/system/elevate":
            core.relaunch_admin()
            return self._json({"ok": True})
        if p == "/api/system/recheck":
            return self._json({"ok": True, "items": core.run_system_check()})
        if p == "/api/system/fix":
            what = b.get("id")
            if what == "ordner":
                core.open_folder(core.data_dir())
                return self._json({"ok": True})
            if what == "webview2":
                return self._json({"ok": True, "job": core.start_job(core.fix_webview2)})
            raise ValueError("Dafür gibt es keine automatische Behebung.")
        if p == "/api/open-url":
            u = str(b.get("url", ""))
            if not u.startswith("https://") or len(u) > 500:
                raise ValueError("Nur https-Links erlaubt.")
            import webbrowser
            webbrowser.open(u)
            return self._json({"ok": True})
        if p == "/api/quit":
            threading.Timer(0.5, lambda: os._exit(0)).start()
            return self._json({"ok": True})
        return self._err("Unbekannte Funktion.", 404)


def make_server(port):
    return ThreadingHTTPServer(("127.0.0.1", port), Handler)


def watchdog(limit=120):
    """Beendet das Programm, wenn die Oberfläche länger nicht mehr gemeldet hat (Tab geschlossen)."""
    while True:
        time.sleep(10)
        if STATE["pinged"] and time.time() - STATE["last_ping"] > limit:
            core.log("Keine Oberfläche mehr offen, beende.")
            os._exit(0)
