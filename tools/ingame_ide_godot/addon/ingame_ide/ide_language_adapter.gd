class_name IdeLanguageAdapter
extends RefCounted
## Interface every in-game language runner implements (MIT, original). The run controller only talks to this.
## Adapters must keep code inside the game's own sandbox: no OS, no real filesystem, no network, no Godot objects.

## Short id shown in the UI, e.g. "harborscript".
func id() -> String:
	return "none"

## File extensions this adapter runs, e.g. [".harbor"].
func extensions() -> Array:
	return []

## Begin a run. ctx = {"print": Callable(String), "vfs": IdeVfs, "host": {name: Callable}, "limits": {...}, "path": String}
## Returns {"ok": true} or {"ok": false, "error": "..."}.
func start(_source: String, _ctx: Dictionary) -> Dictionary:
	return {"ok": false, "error": "not implemented"}

## Advance the run. budget_steps / deadline_usec bound the work for this frame. Returns
## "running" | "done" | "error" | "stopped".
func step(_budget_steps: int, _deadline_usec: int) -> String:
	return "error"

func stop() -> void:
	pass

## Error text when step() returned "error".
func last_error() -> String:
	return ""

## Steps used so far (0 if the adapter doesn't count steps).
func steps_used() -> int:
	return 0

## True when the work happens elsewhere (wall-clock limits apply instead of CPU limits).
func is_async() -> bool:
	return false
