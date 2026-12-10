import json, os, tempfile, unittest
from campus_os import transit as T, server
from campus_os.vfs import FakeFS, ConsentError
from labs import last_bus_lab as L


class TransitTests(unittest.TestCase):
    def setUp(self):
        self.profile = os.path.join(tempfile.mkdtemp(), "p.json")

    def unlock(self):
        self.assertTrue(L.evaluate(L.REFERENCE_SOLUTION, self.profile)["passed"])

    def test_locked_until_lab_passed(self):
        r = T.run_tool(self.profile)
        self.assertFalse(r["ok"]); self.assertTrue(r["locked"]); self.assertIn("last-bus lab", r["message"])
        L.evaluate(L.STARTER, self.profile)  # failed attempt does not unlock
        self.assertTrue(T.run_tool(self.profile)["locked"])

    def test_forged_unlock_without_passed_receipt_is_locked(self):
        with open(self.profile, "w") as f:
            json.dump({"unlocked_tools": [T.TOOL], "receipts": []}, f)
        self.assertTrue(T.run_tool(self.profile)["locked"])

    def test_runs_after_unlock_and_matches_lab_story(self):
        self.unlock()
        r = T.run_tool(self.profile)
        self.assertTrue(r["ok"]); self.assertEqual(r["nights"], 28)
        self.assertEqual(max(r["avg_by_stop"], key=r["avg_by_stop"].get), "Cafe Row")
        self.assertGreater(r["avg_by_stop"]["Cafe Row"], 3)
        self.assertTrue(all(d["stop"] == "Cafe Row" for d in r["dropouts"]))
        self.assertGreater(len(r["dropouts"]), 5)
        self.assertEqual(len(r["gaps"]), 1); self.assertEqual(r["gaps"][0]["stop"], "Dorm Gate")
        self.assertEqual(r["unreadable_lines"], 1)

    def test_mystery_hook_discoverable_not_an_exploit(self):
        self.unlock()
        r = T.run_tool(self.profile)
        self.assertEqual(r["clue"]["host"], "registrar.harbor.campus")
        self.assertIn(T.ODD_SSID, r["summary"]); self.assertIn("ODD PATTERN", r["summary"])
        for bad in ("password", "exploit", "payload", "inject"):
            self.assertNotIn(bad, r["summary"].lower())

    def test_no_clue_when_no_pattern(self):
        texts = {"/x/1.log": "2026-09-01T23:50 BUS=LAST STOP=Cafe_Row SENSOR=OK COUNT=5\n"}
        self.assertIsNone(T.find_clue(T.parse(texts)))

    def test_deterministic_and_seeded(self):
        self.assertEqual(T.generate_logs(1), T.generate_logs(1))
        self.assertNotEqual(T.generate_logs(1), T.generate_logs(2))

    def test_parser_handles_clipboard_and_garbage(self):
        txt = ("2026-09-01T23:50 BUS=LAST STOP=Cafe_Row SENSOR=DROP COUNT=0\n"
               "2026-09-01T23:52 CLIPBOARD STOP=Cafe_Row COUNT=6\nnonsense\n")
        p = T.parse({"a": txt})
        self.assertEqual(p["per_stop"]["Cafe Row"]["nights"]["2026-09-01"], 6)
        self.assertEqual(p["unreadable_lines"], 1)

    def test_single_night_and_missing_night(self):
        self.unlock()
        self.assertEqual(T.run_tool(self.profile, night="2026-09-02")["nights"], 1)
        self.assertFalse(T.run_tool(self.profile, night="1999-01-01")["ok"])

    def test_consent_receipt_logged_and_token_revoked(self):
        self.unlock()
        fs = T.make_vfs()
        r = T.run_tool(self.profile, fs=fs)
        ops = [e["op"] for e in fs.log]
        self.assertIn("grant", ops); self.assertIn("revoke", ops); self.assertTrue(all(e["ok"] for e in fs.log))
        self.assertEqual(r["receipt"]["entries"], len(fs.log) - 0)
        with self.assertRaises(ConsentError):
            fs.read(f"{T.LOG_DIR}/2026-09-01.log", None)  # no token, no read

    def test_http_bridge(self):
        c, r = server.handle("POST", "/tool/transit", {"profile": self.profile})
        self.assertEqual(c, 200); self.assertTrue(r["locked"])
        self.unlock()
        c, r = server.handle("POST", "/tool/transit", {"profile": self.profile})
        self.assertTrue(r["ok"])

    def test_cli(self):
        from campus_os.cli import main
        self.assertEqual(main(["tool", "transit", "--profile", self.profile]), 1)
        self.unlock()
        self.assertEqual(main(["tool", "transit", "--profile", self.profile]), 0)


if __name__ == "__main__":
    unittest.main()
