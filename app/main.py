# -*- coding: utf-8 -*-
"""Startpunkt: startet den lokalen Server und öffnet die Oberfläche im Browser."""
import argparse
import json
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


def main():
    ap = argparse.ArgumentParser(description=V.APP_NAME)
    ap.add_argument("--port", type=int, default=V.DEFAULT_PORT)
    ap.add_argument("--no-browser", action="store_true", help="Browser nicht öffnen")
    ap.add_argument("--keep", action="store_true", help="auch ohne offene Oberfläche weiterlaufen")
    ap.add_argument("--check-update", action="store_true", help="nur nach Updates suchen und Ergebnis ausgeben")
    ap.add_argument("--version", action="store_true")
    a = ap.parse_args()

    if a.version:
        print(V.VERSION)
        return
    if a.check_update:
        print(json.dumps(core.check_app_update(), ensure_ascii=False, indent=2))
        return

    url = "http://127.0.0.1:%d/" % a.port
    if already_running(a.port):
        if not a.no_browser:
            webbrowser.open(url)
        return
    try:
        srv = server.make_server(a.port)
    except OSError as e:
        print("Port %d belegt: %s" % (a.port, e))
        sys.exit(1)

    core.log("Start %s %s auf %s" % (V.APP_NAME, V.VERSION, url))
    if not a.keep:
        threading.Thread(target=server.watchdog, daemon=True).start()
    s = core.load_settings()
    if s["auto_check"]:
        def loop():
            while True:
                core.background_check()
                time.sleep(6 * 3600)
        threading.Thread(target=loop, daemon=True).start()
    if not a.no_browser:
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    print("%s läuft auf %s (Strg+C beendet)" % (V.APP_NAME, url))
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
