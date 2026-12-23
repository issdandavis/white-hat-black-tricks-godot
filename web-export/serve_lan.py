#!/usr/bin/env python3
"""White Hat, Black Tricks - private LAN test server for the web build (phone / tablet testing).
Run on your laptop from inside this web-export folder:   python serve_lan.py      (Ctrl+C to stop)
It serves ONLY this folder, only while it runs, to devices on your own Wi-Fi. Nothing is uploaded anywhere.
The build contains your real dorm/PC parts list (data/dorm_items.json): don't put this folder on a public host.

Godot web builds need a "secure context" (https or localhost). Plain http from a laptop isn't one, so on the
phone/tablet do this once in Chrome:
  1. open  chrome://flags/#unsafely-treat-insecure-origin-as-secure
  2. type the address this script prints (e.g. http://192.168.1.23:8060), set the flag to Enabled, tap Relaunch
  3. open that same address. Turn the tablet sideways (landscape). Tap to start.
"""
import http.server, socket, socketserver, os, sys

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8060
os.chdir(os.path.dirname(os.path.abspath(__file__)))

class H(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map,
                      ".wasm": "application/wasm", ".pck": "application/octet-stream", ".js": "text/javascript"}
    def end_headers(self):
        self.send_header("Cache-Control", "no-cache")
        super().end_headers()

def lan_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()

socketserver.TCPServer.allow_reuse_address = True
with socketserver.ThreadingTCPServer(("0.0.0.0", PORT), H) as httpd:
    print("White Hat, Black Tricks web build")
    print("  on this laptop : http://localhost:%d" % PORT)
    print("  on your tablet : http://%s:%d   (same Wi-Fi; see the chrome://flags note at the top of this file)" % (lan_ip(), PORT))
    print("Ctrl+C to stop.")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
