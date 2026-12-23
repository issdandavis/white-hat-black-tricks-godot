extends RefCounted
class_name TownData
## Synthetic mini town for skatepipe tests (original, MIT). Same const layout as a generated town_data.gd.

const DISTRICTS := [["Test Block", -60.0, -60.0, 60.0, 60.0, "#ffffff", "test", "A flat test block."]]

const ROADS := [[-60.0, 0.0, 60.0, 0.0, 8.0, "Test St"]]

const PLATFORMS := [[20.0, -10.0, 40.0, 10.0, 1.0, "#cccccc", "Deck"], [-40.0, -10.0, -20.0, 10.0, 0.15, "#cccccc", "Curbline"], [-40.0, 30.0, -20.0, 50.0, 0.5, "#cccccc", "Ledgeblock"], [-6.0, -50.0, 10.0, -30.0, 1.7, "#cccccc", "Stairtop"]]

const RAMPS := []

const STAIRS := [[0.0, 4.0, -30.0, -20.0, 1.7, 0.0, "Test Stairs"]]

const BUILDINGS := [["test", 50.0, 50.0, 8.0, 8.0, 6.0, "#888888", "SHED", "#ffffff", "s"]]

const RAILS := [[-5.0, 0.6, 20.0, 5.0, 0.6, 20.0]]

const LEDGES := [[10.0, 30.0, 6.0, 1.0, 0.45, "#ffffff"]]

const QPIPES := []

const CONTAINERS := []

const SPOTS := {"test_bench": [12.0, 28.0, false, null]}

const GRAPH_NODES := [[-50.0, -2.0], [-10.0, -2.0], [0.0, -2.0], [10.0, -2.0], [50.0, -2.0], [2.0, -35.0], [2.0, -15.0], [0.0, 20.0], [10.0, 25.0]]

const GRAPH_EDGES := [[0.0, 1.0], [1.0, 2.0], [2.0, 3.0], [3.0, 4.0], [2.0, 6.0], [6.0, 5.0], [2.0, 7.0], [7.0, 8.0]]

static func ground_y(x: float, z: float) -> float:
	return 0.0
