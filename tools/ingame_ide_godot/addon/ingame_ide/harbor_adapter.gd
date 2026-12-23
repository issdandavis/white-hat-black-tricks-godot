class_name IdeHarborAdapter
extends IdeLanguageAdapter
## Runs .harbor files in the HarborScript VM (MIT, original).

var vm := HarborScript.new()

func id() -> String:
	return "harborscript"

func extensions() -> Array:
	return [".harbor"]

func start(source: String, ctx: Dictionary) -> Dictionary:
	vm = HarborScript.new()
	var lim: Dictionary = ctx.get("limits", {})
	vm.max_steps = int(lim.get("max_steps", vm.max_steps))
	vm.max_output_lines = int(lim.get("max_output_lines", vm.max_output_lines))
	var c := vm.compile(source)
	if not c["ok"]:
		return c
	vm.start({"print": ctx.get("print"), "vfs": ctx.get("vfs"), "host": ctx.get("host", {})})
	return {"ok": true}

func step(budget_steps: int, deadline_usec: int) -> String:
	return vm.step(budget_steps, deadline_usec)

func stop() -> void:
	vm.stop()

func last_error() -> String:
	return vm.error

func steps_used() -> int:
	return vm.steps
