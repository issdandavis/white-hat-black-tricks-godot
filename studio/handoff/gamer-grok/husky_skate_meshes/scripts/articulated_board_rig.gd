class_name ArticulatedBoardRig
extends RefCounted
## Drives the ORIGINAL Harbor End articulated skateboard GLBs
## (harbor_board_stiff.glb / harbor_board_soft.glb) from a physics deck-roll angle.
##
## Godot frame after glTF import: +Y up, -Z = nose/forward, +X = board right.
##
## Lean-to-steer coupling (published HUSKY relation, paper Eq. 1):
##     tan(sigma) = tan(lambda) * sin(gamma)
##   gamma  = deck roll, lambda = kingpin rake = 30 deg (tan 30 = 0.5774),
##   sigma  = truck steering (axle yaw).  Front and rear trucks steer in OPPOSITE
##   directions (paper Table V: front hinge axis 0 0 1, rear 0 0 -1).
##
## Usage:
##   var rig := ArticulatedBoardRig.new()
##   rig.bind(board_instance)            # instance of harbor_board_*.glb
##   rig.set_roll_rad(physics_deck_roll) # every physics/visual frame
##   rig.spin_wheels(forward_speed_mps, delta)

const MAX_ROLL_RAD := 0.20071286      # 11.5 deg (= 0.2 rad joint limit rounded)
const RAKE_RAD := 0.5235987756       # 30 deg kingpin rake
const WHEEL_RADIUS := 0.027          # metres
const DECK_PIVOT_HEIGHT := 0.09675    # DeckPivot origin height above ground (m)

## Preset physics hints (paper App. H identified tilt PD gains).
const PRESETS := {
	"stiff": {"bushing_duro": "95A", "tilt_kp": 34.835, "tilt_kd": 0.540, "period_s": 0.107},
	"soft": {"bushing_duro": "82A", "tilt_kp": 14.677, "tilt_kd": 0.402, "period_s": 0.185},
}

var root: Node3D
var deck_pivot: Node3D
var front_base: Node3D
var rear_base: Node3D
var front_hanger: Node3D
var rear_hanger: Node3D
var wheels: Array[Node3D] = []

var _rest := {}          # node -> Transform3D (local rest)
var _rest_board := {}    # node -> Transform3D relative to BoardRoot
var _wheel_rest := {}    # wheel -> Basis
var _spin := 0.0
var roll_rad := 0.0
var front_steer_rad := 0.0
var rear_steer_rad := 0.0


func _find(n: Node, nm: String) -> Node3D:
	if String(n.name) == nm:
		return n as Node3D
	for c in n.get_children():
		var r := _find(c, nm)
		if r != null:
			return r
	return null


func bind(board: Node) -> bool:
	root = _find(board, "BoardRoot")
	if root == null:
		push_error("ArticulatedBoardRig: BoardRoot not found")
		return false
	deck_pivot = _find(root, "DeckPivot")
	front_base = _find(root, "FrontTruckBaseplate")
	rear_base = _find(root, "RearTruckBaseplate")
	front_hanger = _find(root, "FrontTruckHangerPivot")
	rear_hanger = _find(root, "RearTruckHangerPivot")
	wheels.clear()
	for w in ["WheelFL", "WheelFR", "WheelRL", "WheelRR"]:
		var wn := _find(root, w)
		if wn != null:
			wheels.append(wn)
			_wheel_rest[wn] = wn.transform.basis
	if deck_pivot == null or front_base == null or rear_base == null or front_hanger == null or rear_hanger == null or wheels.size() != 4:
		push_error("ArticulatedBoardRig: articulated node tree incomplete")
		return false
	for n in [deck_pivot, front_base, rear_base, front_hanger, rear_hanger]:
		_rest[n] = n.transform
		_rest_board[n] = _to_board(n)
	return true


func _to_board(n: Node3D) -> Transform3D:
	var t := Transform3D.IDENTITY
	var cur: Node = n
	while cur != null and cur != root:
		if cur is Node3D:
			t = (cur as Node3D).transform * t
		cur = cur.get_parent()
	return t


## Truck steer angle sigma for a deck roll gamma.
static func steer_from_roll(gamma: float) -> float:
	return atan(tan(RAKE_RAD) * sin(gamma))


## Roll the baseplates WITH the deck about the deck roll axis (they are bolted to it).
func _rolled_about_deck_axis(rest_board: Transform3D, gamma: float) -> Transform3D:
	var pivot := Vector3(0.0, DECK_PIVOT_HEIGHT, 0.0)
	var rot := Basis(Vector3(0.0, 0.0, 1.0), gamma)
	return Transform3D(rot * rest_board.basis, pivot + rot * (rest_board.origin - pivot))


func set_roll_rad(gamma: float) -> void:
	gamma = -clampf(gamma, -MAX_ROLL_RAD, MAX_ROLL_RAD)   # input: negative = LEFT carve (left rail -X drops)
	roll_rad = gamma
	var sigma := steer_from_roll(gamma)
	# Convention: +gamma = deck roll about +Z (right side +X rises, left side drops).
	# Front axle yaws negative about +Y, rear axle positive -> board turns toward the low side.
	front_steer_rad = -sigma
	rear_steer_rad = sigma

	var roll_b := Basis(Vector3(0.0, 0.0, 1.0), gamma)

	# 1) Deck rolls about its longitudinal axis.
	deck_pivot.transform = _rolled_about_deck_axis(_rest_board[deck_pivot], gamma)

	# 2) Baseplates are bolted to the deck: same roll about the same axis.
	var fb := _rolled_about_deck_axis(_rest_board[front_base], gamma)
	var rb := _rolled_about_deck_axis(_rest_board[rear_base], gamma)
	front_base.transform = fb
	rear_base.transform = rb

	# 3) Hangers stay level with the ground (wheels planted) and yaw by the steer angle.
	#    Local = inverse(parent board transform) * desired board-space transform.
	_drive_hanger(front_hanger, front_base, fb, front_steer_rad)
	_drive_hanger(rear_hanger, rear_base, rb, rear_steer_rad)


func _drive_hanger(hanger: Node3D, base: Node3D, base_board: Transform3D, yaw: float) -> void:
	var rest_h: Transform3D = _rest_board[hanger]
	var yaw_b := Basis(Vector3(0.0, 1.0, 0.0), yaw)
	# Rotate the hanger about the vertical axis through its own pivot origin.
	var desired := Transform3D(yaw_b * rest_h.basis, rest_h.origin)
	var local := base_board.affine_inverse() * desired
	hanger.transform = local


func set_roll_deg(deg: float) -> void:
	set_roll_rad(deg_to_rad(deg))


## Spin all wheels about their local X axle. Positive speed rolls forward (-Z).
func spin_wheels(forward_speed_mps: float, delta: float) -> void:
	_spin += forward_speed_mps / WHEEL_RADIUS * delta
	_spin = wrapf(_spin, -PI, PI)
	for w in wheels:
		w.transform.basis = (_wheel_rest[w] as Basis) * Basis(Vector3(1.0, 0.0, 0.0), -_spin)


func set_wheel_spin(angle_rad: float) -> void:
	_spin = angle_rad
	for w in wheels:
		w.transform.basis = (_wheel_rest[w] as Basis) * Basis(Vector3(1.0, 0.0, 0.0), -_spin)
