import json
import tempfile
import unittest
from pathlib import Path

from hbt_cs import checks, gen
from hbt_cs import world as W


class GeneratorTests(unittest.TestCase):
    def test_deterministic(self):
        a = gen.generate(11, [], trace=True)
        b = gen.generate(11, [], trace=True)
        self.assertEqual(a["files"], b["files"])
        self.assertNotEqual(a["files"]["startup"], gen.generate(12, [], trace=True)["files"]["startup"])

    def test_output_layout(self):
        with tempfile.TemporaryDirectory() as d:
            m = gen.generate(2, [], Path(d), trace=False)
            names = {p.stem for p in (Path(d) / "scenes").glob("*.txt")}
            self.assertIn("startup", names)
            self.assertIn("lib", names)
            self.assertIn("last_bus", names)
            self.assertTrue(all(s["scene"] in names for s in m["spine"]))
            self.assertEqual(m["spine"][-1]["scene"], "last_bus")
            self.assertTrue((Path(d) / "manifest.json").exists())
            self.assertNotIn("[[T", "".join(m["files"].values()))  # no markers without --trace

    def test_tags_flow_into_startup_and_scenes(self):
        m = gen.generate(4, ["athletic=90", "lab_passed=true", "clue_found=true", "time_of_day=evening"], trace=True)
        st = m["files"]["startup"]
        self.assertIn("*create athletic 90", st)
        self.assertIn("*create lab_passed true", st)
        self.assertIn("*create tool_used true", st)  # clue_found implies the tool already ran
        self.assertIn("*create clue_available true", st)
        self.assertIn("athletic", "".join(v for k, v in m["files"].items() if k not in ("startup", "lib")))

    def test_schedule_text_comes_from_slice(self):
        lib = gen.generate(1, [])["files"]["lib"]
        for n in W.roster():
            for e in n.schedule:
                if e.line:
                    self.assertIn(W.clean_line(e.line), lib)

    def test_mutations_change_the_game(self):
        base = gen.generate(5, [], trace=True)["files"]
        for m in gen.MUTATIONS:
            mut = gen.generate(5, [], trace=True, mutate=[m])["files"]
            # a mutation only bites where its beat exists; just make sure the option is accepted
            self.assertIsInstance(mut, dict)
        self.assertNotEqual(gen.generate(5, [], trace=True, mutate=["npc_follows"])["files"]["drift_01"], base["drift_01"])
        with self.assertRaises(ValueError):
            gen.generate(1, [], mutate=["nope"])


def ev(**kw):
    return {k: str(v) for k, v in kw.items()}


GOOD = [
    ev(ev="start"),
    ev(ev="beat", beat="cafe_shift", clock=420, loc="cafe", mara="cafe", attendant="laundromat", jogger="offscreen", neighbor="arcade" if False else W.npc("neighbor").area_at(420), lab="false", tool="false", clue="false", scripted="none"),
    ev(ev="talk", npc="mara", clock=420, loc="cafe", spot="cafe_counter", line=W.clean_line(W.npc("mara").entry_at(420).line)),
    ev(ev="end", how="walk", clock=1430),
]


class CheckRunTests(unittest.TestCase):
    def rules(self, events):
        return {r for r, _ in checks.check_run(events)}

    def test_good_trace_is_clean(self):
        self.assertEqual(self.rules(GOOD), set())

    def test_mara_off_schedule(self):
        e = [dict(x) for x in GOOD]
        e[1]["clock"] = e[2]["clock"] = "180"   # 03:00, she's offscreen
        self.assertIn("NPC_OFF_SCHEDULE", self.rules(e))

    def test_follow_detected(self):
        e = [dict(x) for x in GOOD] + [ev(ev="talk", npc="neighbor", clock=500, loc="bus_stop", spot="follows", line="x")]
        self.assertIn("NPC_FOLLOWS_OR_TELEPORTS", self.rules(e))

    def test_late_boarding_and_ghost_bus(self):
        e = GOOD[:-1] + [ev(ev="board", clock=W.bus()["depart"] + 2, bus="true", mara="on_bus"), GOOD[-1]]
        self.assertIn("BUS_BOARDED_AFTER_LAST", self.rules(e))
        e = GOOD[:-1] + [ev(ev="board", clock=1310, bus="false", mara="x"), GOOD[-1]]
        self.assertIn("BUS_BOARDED_NO_BUS", self.rules(e))

    def test_tool_gate(self):
        e = GOOD[:-1] + [ev(ev="tool", lab="false", clock=500), GOOD[-1]]
        self.assertIn("TOOL_USED_WITHOUT_LAB", self.rules(e))

    def test_first_fall(self):
        e = GOOD[:-1] + [ev(ev="first_fall", who="neighbor", athletic=45, witness="landing", clock=1100), GOOD[-1]]
        self.assertIn("FIRST_FALL_NOT_ATHLETIC", self.rules(e))
        e = GOOD[:-1] + [ev(ev="first_fall", who="neighbor", athletic=70, witness="bench", clock=1100), GOOD[-1]]
        self.assertIn("FIRST_FALL_NO_WITNESS", self.rules(e))
        e = GOOD[:-1] + [ev(ev="first_fall", who="neighbor", athletic=70, witness="landing", clock=1100), GOOD[-1]]
        self.assertEqual(self.rules(e), set())

    def test_punching_down(self):
        e = GOOD[:-1] + [ev(ev="punch", target="first_year", tier="down", clock=500), GOOD[-1]]
        self.assertTrue({"PUNCH_DOWN", "PUNCH_ON_BYSTANDER"} <= self.rules(e))
        e = GOOD[:-1] + [ev(ev="punch", target="attendant", tier="up", clock=500), GOOD[-1]]
        self.assertIn("PUNCH_ON_BYSTANDER", self.rules(e))

    def test_pile_on_cost(self):
        e = GOOD[:-1] + [ev(ev="pile_on", first_year=0, boundary="false", clock=500), GOOD[-1]]
        self.assertIn("PILE_ON_WITHOUT_COST", self.rules(e))
        e = GOOD[:-1] + [ev(ev="pile_on", first_year=-1, boundary="true", clock=500), GOOD[-1]]
        self.assertEqual(self.rules(e), set())

    def test_boundary_bond_rise(self):
        e = GOOD[:-1] + [ev(ev="pile_on", first_year=-1, boundary="true", bond=-2, clock=500), ev(ev="end", how="walk", clock=1430, bond=1, lab="false", clue="false", first_fall="none", rep=80)]
        self.assertIn("MARA_BOUNDARY_BROKEN", self.rules(e))

    def test_clock_backwards(self):
        e = GOOD[:-1] + [ev(ev="beat", beat="x", clock=100, loc="cafe", mara="offscreen", attendant="offscreen", jogger="offscreen", neighbor=W.npc("neighbor").area_at(100), lab="false", tool="false", clue="false", scripted="none"), GOOD[-1]]
        self.assertIn("CLOCK_BACKWARDS", self.rules(e))

    def test_parse_trace(self):
        got = checks.parse_trace("hi [[T ev=talk|npc=mara|line=Hello there...]] more [[T ev=end|clock=3]]")
        self.assertEqual(got[0]["line"], "Hello there...")
        self.assertEqual(got[1]["ev"], "end")


class ConformanceTests(unittest.TestCase):
    def test_backend_rules_hold_and_findings_are_known(self):
        res = checks.conformance(range(2000, 2010))
        failed = [c for c in res["checks"] if not c["passed"]]
        self.assertEqual(failed, [], failed)
        self.assertLessEqual(set(res["findings"]), set(checks.KNOWN_ISSUES))


if __name__ == "__main__":
    unittest.main()
