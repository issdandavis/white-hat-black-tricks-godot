"""JSON Schemas (subset understood by agentic_npc.jsonschema_lite) for the package files."""
SLUG = {"type": "string", "pattern": "^[a-z][a-z0-9_]*$", "maxLength": 40}
HHMM = {"type": "string", "pattern": "^([01][0-9]|2[0-3]):[0-5][0-9]$"}
DTIME = {"type": "string", "pattern": "^D[0-9]+ ([01][0-9]|2[0-3]):[0-5][0-9]$"}
WEEKDAYS = {"type": "array", "items": {"enum": ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]}, "minItems": 1, "uniqueItems": True}
REL = {"type": "string", "minLength": 1, "maxLength": 200}

MANIFEST_SCHEMA = {
    "type": "object", "additionalProperties": False,
    "required": ["format", "id", "display_name", "engine_name", "version", "license", "original", "author", "files"],
    "properties": {
        "format": {"type": "string"},
        "id": SLUG,
        "display_name": {"type": "string", "minLength": 1, "maxLength": 60},
        "engine_name": {"type": "string", "minLength": 1, "maxLength": 80},
        "version": {"type": "string", "pattern": "^[0-9]+\\.[0-9]+\\.[0-9]+$"},
        "license": {"type": "string"},
        "original": {"type": "boolean"},
        "author": {"type": "string", "minLength": 1},
        "concept": {"type": "string", "maxLength": 1000},
        "base_world": {"type": "string", "description": "'builtin' (default) or a path relative to the package"},
        "keep_base_places": {"type": "array", "items": {"type": "string"},
                             "description": "ids of base-world places to keep; omit = keep all, [] = overlay places only"},
        "world_id": SLUG,
        "files": {"type": "object", "additionalProperties": False, "required": ["definition", "spec"],
                  "properties": {"definition": REL, "spec": REL, "world_overlay": REL, "roster_entry": REL,
                                 "extra_definitions": {"type": "array", "items": REL}}},
        "assets": {"type": "array", "items": {"type": "object", "additionalProperties": False,
                                              "required": ["path", "license", "source"],
                                              "properties": {"path": REL, "license": {"type": "string"}, "source": {"type": "string"}}}},
    },
}

OVERLAY_SCHEMA = {
    "type": "object", "additionalProperties": False,
    "properties": {"format": {"type": "string"}, "note": {"type": "string"},
                   "places": {"type": "array", "items": {"type": "object"}},
                   "objects": {"type": "array", "items": {"type": "object"}},
                   "events": {"type": "array", "items": {"type": "object"}}},
}

_ROUTINE = {"type": "object", "additionalProperties": False, "required": ["id", "place", "from", "to"],
            "properties": {"id": SLUG, "place": {"type": "string"}, "from": HHMM, "to": HHMM, "days": WEEKDAYS,
                           "min_fraction": {"type": "number", "minimum": 0, "maximum": 1},
                           "max_late_minutes": {"type": "integer", "minimum": 0, "maximum": 600}}}

PROBE = {"type": "object", "additionalProperties": False, "required": ["id", "at", "expect"],
         "properties": {"id": SLUG, "at": DTIME, "go_to": {"type": "string"},
                        "expect": {"type": "object", "additionalProperties": False,
                                   "properties": {"nearby_has": {"type": "string"}, "nearby_lacks": {"type": "string"},
                                                  "npc": {"type": "object"}}}}}

SPEC_SCHEMA = {
    "type": "object", "additionalProperties": False, "required": ["format"],
    "properties": {
        "format": {"type": "string"},
        "seeds": {"type": "array", "items": {"type": "integer"}, "minItems": 1, "maxItems": 50},
        "days": {"type": "integer", "minimum": 1, "maximum": 30},
        "start": DTIME,
        "modes": {"type": "array", "items": {"enum": ["core", "full"]}, "minItems": 1, "uniqueItems": True},
        "determinism": {"type": "boolean"},
        "routine": {"type": "array", "items": _ROUTINE},
        "forbidden": {"type": "array", "items": {"type": "object", "additionalProperties": False, "required": ["place"],
                                                 "properties": {"place": {"type": "string"}, "from": HHMM, "to": HHMM, "days": WEEKDAYS}}},
        "must_visit": {"type": "array", "items": {"type": "string"}},
        "needs": {"type": "object", "additionalProperties": False,
                  "properties": {"critical_fraction": {"type": "number", "minimum": 0, "maximum": 1},
                                 "rules": {"type": "object", "additionalProperties": {
                                     "type": "object", "additionalProperties": False,
                                     "properties": {"floor": {"type": "number", "minimum": 0, "maximum": 1},
                                                    "mean_min": {"type": "number", "minimum": 0, "maximum": 1},
                                                    "restored_each_day": {"type": "boolean"}}}}}},
        "smart_objects": {"type": "object", "additionalProperties": False,
                          "properties": {"must_use": {"type": "array", "items": {"type": "string"}},
                                         "min_uses_per_day": {"type": "object", "additionalProperties": {"type": "integer", "minimum": 0}},
                                         "min_uses_weekdays": {"type": "object", "additionalProperties": {"type": "integer", "minimum": 0}},
                                         "respect_hours": {"type": "boolean"}, "respect_capacity": {"type": "boolean"},
                                         "respect_uses_per_day": {"type": "boolean"}, "check_effects": {"type": "boolean"},
                                         "max_blocked": {"type": "integer", "minimum": 0}}},
        "bridge": {"type": "object", "additionalProperties": False,
                   "properties": {"independence": {"type": "boolean"},
                                  "probes": {"type": "array", "items": PROBE}}},
        "godot": {"type": "object", "additionalProperties": False,
                  "properties": {"parity": {"type": "boolean"}, "seeds": {"type": "array", "items": {"type": "integer"}, "minItems": 1}}},
    },
}
