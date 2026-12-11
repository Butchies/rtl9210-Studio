# -*- coding: utf-8 -*-
"""Startpunkt von RTL9210 Studio.

Normalfall: eigenes Programmfenster (WebView2 unter Windows), kein Browser.
Fallback: Läuft kein Fenstermodul, öffnet sich die Oberfläche im Standardbrowser.
"""
import argparse
import json
import os
import sys
import threading
import time
import urllib.request
import webbrowser

import core
import server
import version as V


def already_running(port):
    try:
        with urllib.request.urlopen("http://127.0.0.1:%d/api/info" % port, timeout=1.5) as r:
            return r.status == 200
    except Exception:  # noqa
        return False


def bind(port):
    try:
        return server.make_server(port)
    except OSError:
        return server.make_server(0)  # freier Port, falls 9210 belegt ist


def background_updates():
    while True:
        core.background_check()
        time.sleep(6 * 3600)


def run_window(url):
    """Eigenes Fenster. Gibt False zurück, wenn kein Fenster geöffnet werden konnte."""
    try:
        import webview
    except Exception as e:  # noqa
        core.log("Fenstermodul fehlt: %r" % e)
        return False
    t0 = time.time()
    try:
        webview.create_window(V.APP_NAME, url, width=1200, height=800, min_size=(940, 620), text_select=True)
        kw = {"storage_path": core.sub_dir("webview")}
        if core.IS_WIN:
            kw["gui"] = "edgechromium"
        webview.start(**kw)
    except Exception as e:  # noqa
        core.log("Fenster nicht möglich: %r" % e)
        return False
    return time.time() - t0 > 3  # sehr kurze Laufzeit = Fenster kam nie hoch


def selftest(outfile):
    """Prüft das fertige Paket ohne Fenster: Server, Oberfläche, Schriften, Bibliothek, Fenstermodul."""
    res = []
    srv = server.make_server(0)
    port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    def get(p):
        with urllib.request.urlopen("http://127.0.0.1:%d%s" % (port, p), timeout=10) as r:
            return r.read()
    try:
        assert b"RTL9210" in get("/"), "Oberfläche"
        res.append("OK Oberfläche")
        assert get("/app.js") and get("/fonts.css") and get("/theme.css"), "Dateien"
        assert len(get("/fonts/outfit-latin-wght-normal.woff2")) > 1000, "Schrift"
        res.append("OK Schriften")
        info = json.loads(get("/api/info"))
        assert info["ok"] and info["version"] == V.VERSION, "Info"
        res.append("OK Server %s" % info["version"])
        assert json.loads(get("/api/docs/manual"))["text"], "Anleitung"
        res.append("OK Anleitung")
        fw = json.loads(get("/api/firmware"))
        assert len(fw["items"]) > 10, "Firmware-Liste"
        res.append("OK Firmware-Liste %d (%s)" % (len(fw["items"]), fw["quelle"]))
        res.append("Bibliothek: %s" % ("ja" if info["bibliothek"] else "nein"))
        chk = json.loads(get("/api/system"))["items"]
        assert chk and all(c["level"] in ("ok", "warn", "bad") for c in chk), "Systemprüfung"
        res.append("OK Systemprüfung (%s)" % ", ".join("%s=%s" % (c["id"], c["level"]) for c in chk))
        assert not [c for c in chk if c["id"] == "dateien" and c["level"] != "ok"], "Programmdateien unvollständig"
        try:
            import webview  # noqa
            res.append("OK Fenstermodul")
        except Exception as e:  # noqa
            res.append("FEHLER Fenstermodul: %r" % e)
    except Exception as e:  # noqa
        res.append("FEHLER %r" % e)
    with open(outfile, "w", encoding="utf-8") as f:
        f.write("\n".join(res) + "\n")
    os._exit(0 if not any(x.startswith("FEHLER") for x in res) else 1)


def main():
    ap = argparse.ArgumentParser(description=V.APP_NAME)
    ap.add_argument("--port", type=int, default=V.DEFAULT_PORT)
    ap.add_argument("--browser", action="store_true", help="Oberfläche im Browser statt im eigenen Fenster")
    ap.add_argument("--no-browser", action="store_true", help="nur Server starten, nichts öffnen")
    ap.add_argument("--keep", action="store_true", help="auch ohne offene Oberfläche weiterlaufen")
    ap.add_argument("--check-update", action="store_true", help="nur nach Updates suchen und Ergebnis ausgeben")
    ap.add_argument("--selftest", metavar="DATEI", help="Paket prüfen, Ergebnis in DATEI schreiben")
    ap.add_argument("--elevated", action="store_true", help="intern: Neustart mit Administratorrechten")
    ap.add_argument("--version", action="store_true")
    a = ap.parse_args()

    if a.version:
        print(V.VERSION)
        return
    if a.check_update:
        print(json.dumps(core.check_app_update(), ensure_ascii=False, indent=2))
        return
    if a.selftest:
        selftest(a.selftest)
        return
    if a.elevated:  # alte Instanz beendet sich gerade, kurz warten
        for _ in range(40):
            if not already_running(a.port):
                break
            time.sleep(0.5)
    if already_running(a.port):
        print("%s läuft bereits." % V.APP_NAME)
        return

    srv = bind(a.port)
    port = srv.server_address[1]
    url = "http://127.0.0.1:%d/" % port
    core.log("Start %s %s auf %s" % (V.APP_NAME, V.VERSION, url))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    threading.Thread(target=core.run_system_check, daemon=True).start()  # Systemprüfung beim Start
    if core.load_settings()["auto_check"]:
        threading.Thread(target=background_updates, daemon=True).start()

    if a.no_browser:  # nur Server (Autostart, Tests)
        if not a.keep:
            threading.Thread(target=server.watchdog, daemon=True).start()
        try:
            while True:
                time.sleep(3600)
        except KeyboardInterrupt:
            return

    if not a.browser and run_window(url):
        os._exit(0)  # Fenster geschlossen = Programm beenden

    # Fallback oder ausdrücklich gewünscht: Browser
    if not a.keep:
        threading.Thread(target=server.watchdog, daemon=True).start()
    webbrowser.open(url)
    try:
        while True:
            time.sleep(3600)
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
