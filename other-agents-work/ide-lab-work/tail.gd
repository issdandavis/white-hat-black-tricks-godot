

const HARBOR_LAST_BUS_STARTER := "# Does the LAST bus run empty? Prove or disprove the dean.\n# rows: a list of dicts, every value is a string (like a raw CSV).\n# Hints: filter route == \"LAST\"; look at sensor_ok; manual_count is the driver's clipboard.\nfn analyze(rows) {\n    return {\"dean_avg\": 0.0, \"faulty_rows\": 0, \"corrected_avg_by_stop\": {}, \"busiest_stop\": \"\"}\n}\n"

const HARBOR_STARTERS := {
	"intro_python_01": "# Intro to Python - Lab 1: Grade Calculator (HarborScript)\nfn average(scores) {\n    // TODO: return the mean of scores, or 0 if the list is empty\n    return 0\n}\n\nfn letter_grade(avg) {\n    // TODO: 90+ A, 80+ B, 70+ C, 60+ D, otherwise F\n    return \"F\"\n}\n\nfn count_passing(scores, cutoff) {\n    // TODO: how many scores are >= cutoff?\n    return 0\n}\n\nprint(letter_grade(average([90, 80, 70])))\n",
	"harbornet_diag_00": "# HarborNet Diagnostic 00 (HarborScript)\nfn reachable(results) {\n    // TODO: sorted list of hosts whose status is \"up\"\n    return []\n}\n\nfn slowest(ms_by_host) {\n    // TODO: name of the host with the highest latency, \"\" if empty\n    return \"\"\n}\n\nprint(reachable([[\"lms.harborstate.edu\", \"up\"], [\"annex.harborstate.edu\", \"down\"]]))\n",
}


func baked_last_bus() -> Dictionary:
	return {
		"id": "last_bus", "title": "Does the last bus run empty?", "course": "CS 101 Intro to Python (Prof. Ada*)",
		"kind": "analyze_rows", "fn": "analyze", "shell": true, "brief": "\n".join(PackedStringArray(BAKED_LAST_BUS_MAIL)),
		"hints": BAKED_LAST_BUS_HINTS.duplicate(), "starters": {"python": BAKED_LAST_BUS_STARTER, "harbor": HARBOR_LAST_BUS_STARTER},
		"files": {"python": "last_bus_lab.py", "harbor": "last_bus_lab.harbor"}, "rows": parse_csv(BAKED_LAST_BUS_CSV),
		"weights": {"dean_avg": 0.2, "faulty_rows": 0.2, "busiest_stop": 0.3, "corrected_avg_by_stop": 0.3}, "pass_score": 0.75,
		"languages": ["python", "harbor"], "unlock_tool": "harbornet_transit_log_parser",
		"rewards": "Hermes' Ledger (harbornet_transit_log_parser) + 2 academy credits",
	}


func baked_campusos() -> Array:
	var out: Array = []
	for b in BAKED_CAMPUSOS:
		var l: Dictionary = (b as Dictionary).duplicate(true)
		var sol := str(l["solution_file"])
		var files: Dictionary = l["starter_files"]
		var brief := str(files.get("README.txt", ""))
		l["kind"] = "calls"
		l["languages"] = ["python", "harbor"]
		l["files"] = {"python": sol, "harbor": sol.get_basename() + ".harbor"}
		l["starters"] = {"python": str(files.get(sol, "")), "harbor": HARBOR_STARTERS.get(l["id"], harbor_stub(l["tests"]))}
		l["brief"] = brief
		l["hints"] = []
		l["shell"] = brief.contains("ping ") or brief.contains("in the shell")
		l["pass_percent"] = PASS_PERCENT
		l["rewards"] = "unlocks " + str(l["unlock_tool"])
		out.append(l)
	return out
