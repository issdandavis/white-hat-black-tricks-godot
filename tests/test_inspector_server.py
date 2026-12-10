import json, threading, unittest, urllib.request
from campus_os import inspector as I
from campus_os import server


class InspectorTests(unittest.TestCase):
    def test_roundtrip_all_bytes(self):
        for b in range(256):
            v = I.byte_views(b)
            for kind in ("binary", "hex", "balanced_ternary", "dec"):
                self.assertEqual(I.parse_view(kind, str(v[kind])), b, (b, kind))
            if 32 <= b < 127:
                self.assertEqual(I.parse_view("ascii", v["ascii"]), b)
            else:
                self.assertEqual(v["ascii"], ".")

    def test_balanced_ternary_known(self):
        self.assertEqual(I.to_balanced_ternary(0), "0")
        self.assertEqual(I.to_balanced_ternary(5), "+--")
        self.assertEqual(I.to_balanced_ternary(-5), "-++")
        for n in range(-500, 500):
            self.assertEqual(I.from_balanced_ternary(I.to_balanced_ternary(n)), n)

    def test_signed_view(self):
        self.assertEqual(I.byte_views(255)["signed8"], -1)
        with self.assertRaises(ValueError):
            I.byte_views(256)

    def test_clean_frame_has_no_tags(self):
        self.assertEqual(I.anomaly_tags(I.make_frame(1, b"hello")), [])

    def test_anomaly_tags(self):
        f = bytearray(I.make_frame(1, b"hello")); f[-1] ^= 1
        self.assertIn("checksum-mismatch", I.anomaly_tags(bytes(f)))
        self.assertIn("repeated-byte-run", I.anomaly_tags(I.make_frame(2, b"A" * 12)))
        self.assertIn("null-padding", I.anomaly_tags(I.make_frame(2, b"\x00" * 10)))
        self.assertIn("mostly-nonprintable", I.anomaly_tags(I.make_frame(2, bytes([1, 2, 3, 4]))))
        self.assertEqual(I.anomaly_tags(b"XXXXXX"), ["bad-magic"])
        self.assertIn("length-mismatch", I.anomaly_tags(I.make_frame(1, b"abc") + b"z"))


class ServerTests(unittest.TestCase):
    def test_handle(self):
        c, r = server.handle("GET", "/health", {})
        self.assertEqual((c, r["ok"]), (200, True))
        c, r = server.handle("POST", "/inspect", {"hex": I.make_frame(1, b"hi").hex()})
        self.assertEqual(c, 200); self.assertEqual(r["tags"], [])
        self.assertEqual(server.handle("POST", "/inspect", {"hex": "zz"})[0], 400)
        self.assertEqual(server.handle("POST", "/nope", {})[0], 404)

    def test_http_roundtrip(self):
        srv = server.make_server(0)
        port = srv.server_address[1]
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        try:
            req = urllib.request.Request(f"http://127.0.0.1:{port}/byte", json.dumps({"value": 72}).encode(),
                                         {"Content-Type": "application/json"})
            self.assertEqual(json.load(urllib.request.urlopen(req))["ascii"], "H")
            req = urllib.request.Request(f"http://127.0.0.1:{port}/run",
                                         json.dumps({"code": "import os"}).encode())
            self.assertEqual(json.load(urllib.request.urlopen(req))["error"], "policy")
        finally:
            srv.shutdown(); srv.server_close()


if __name__ == "__main__":
    unittest.main()
