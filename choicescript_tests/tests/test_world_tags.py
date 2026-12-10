import unittest

from hbt_cs import tags as T
from hbt_cs import world as W


class WorldTests(unittest.TestCase):
    def test_roster_comes_from_the_slice(self):
        keys = [n.key for n in W.roster()]
        self.assertEqual(sorted(keys), ["attendant", "jogger", "mara", "neighbor"])
        for n in W.roster():
            self.assertEqual(n.schedule[0].minute, 0)
            self.assertEqual([e.minute for e in n.schedule], sorted(e.minute for e in n.schedule))

    def test_lookup_matches_slice_rule(self):
        mara = W.npc("mara")
        self.assertEqual(mara.area_at(7 * 60), "cafe")           # opening shift
        self.assertEqual(mara.area_at(23 * 60 + 20), "bus_stop")  # waiting for the closers' bus
        self.assertEqual(mara.area_at(3 * 60), "offscreen")

    def test_bus_table(self):
        b = W.bus()
        self.assertEqual(b["depart"], 23 * 60 + 45)            # "last bus 23:45": it is gone from then on
        self.assertTrue(W.bus_here(b["last"]))
        self.assertTrue(W.bus_here(b["depart"] - 1))
        self.assertFalse(W.bus_here(b["depart"]))
        self.assertFalse(any(W.bus_here(m) for m in range(b["depart"], 1440)))

    def test_clean_line_is_choicescript_safe(self):
        s = W.clean_line('say "hi" [x] ${y}')
        for bad in ('"', "[", "]", "${"):
            self.assertNotIn(bad, s)


class TagTests(unittest.TestCase):
    def test_same_seed_same_tags(self):
        self.assertEqual(T.fill_tags(5), T.fill_tags(5))
        self.assertNotEqual(T.fill_tags(5)[0], T.fill_tags(6)[0])

    def test_parse_and_habits_shortcut(self):
        g = T.parse_tags(["habits=athletic+prankster", "npcs_present=mara+neighbor", "lab_passed=true", "log_seed=9"])
        self.assertEqual(g["athletic"], "high")
        self.assertEqual(g["studious"], "low")
        self.assertEqual(g["npcs_present"], ["mara", "neighbor"])
        self.assertIs(g["lab_passed"], True)
        self.assertEqual(g["log_seed"], 9)
        with self.assertRaises(ValueError):
            T.parse_tags(["nonsense=1"])
        with self.assertRaises(ValueError):
            T.parse_tags(["noequals"])

    def test_clue_needs_lab_and_pings(self):
        t, notes = T.fill_tags(1, {"clue_found": True, "lab_passed": False, "registrar_pings": False})
        self.assertTrue(t["lab_passed"] and t["registrar_pings"])
        self.assertTrue(notes)

    def test_npcs_present_is_honoured_when_the_schedule_allows(self):
        t, notes = T.fill_tags(3, {"time_of_day": "afternoon", "npcs_present": ["mara"], "location": "cafe"})
        self.assertEqual(t["location"], "cafe")
        self.assertIn("mara", t["npcs_present"])
        self.assertEqual(W.npc("mara").area_at(t["start_clock"]), "cafe")

    def test_impossible_pair_is_trimmed_with_a_note(self):
        # Mara and the neighbor are never in the same place in the slice schedules
        t, notes = T.fill_tags(3, {"npcs_present": ["mara", "neighbor"]})
        self.assertTrue(any("nobody's schedule" in n or "could not seat" in n for n in notes))
        # whoever is listed really is there
        for k in t["npcs_present"]:
            self.assertEqual(W.npc(k).area_at(t["start_clock"]), t["location"])


if __name__ == "__main__":
    unittest.main()
