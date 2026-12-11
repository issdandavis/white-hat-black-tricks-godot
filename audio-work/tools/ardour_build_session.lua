-- Headless Ardour 8 session builder for White Hat, Black Tricks dialogue scenes.
-- Driven by a CONFIG table (see ardour_session.py). Run with ardour8-lua.

local function log(...)
  local t = {}
  for i = 1, select("#", ...) do t[#t+1] = tostring(select(i, ...)) end
  local s = table.concat(t, "\t")
  print(s)
  io.stdout:flush()
end

local COL = {
  dialogue = 0xf0c36aff,
  ambience = 0x6ec4c8ff,
  sfx      = 0xf08a5cff,
  music    = 0xa07cc5ff,
  bus      = 0xe6b84dff,
}

local function add_track(session, name, color)
  local tl = session:new_audio_track(2, 2, nil, 1, name,
    ARDOUR.PresentationInfo.max_order, ARDOUR.TrackMode.Normal, true)
  local t = tl:front()
  assert(t and not t:isnil(), "failed to create track " .. tostring(name))
  if color then t:presentation_info_ptr():set_color(color) end
  log("track", t:name())
  return t
end

local function add_bus(session, name, color)
  local bl = session:new_audio_route(2, 2, nil, 1, name,
    ARDOUR.PresentationInfo.Flag.AudioBus, ARDOUR.PresentationInfo.max_order)
  local b = bl:front()
  assert(b and not b:isnil(), "failed to create bus " .. tostring(name))
  if color then b:presentation_info_ptr():set_color(color) end
  log("bus", b:name())
  return b
end

local function route_to_bus(track, bus)
  local n = track:output():n_ports():n_audio()
  for i = 0, n - 1 do
    local op = track:output():nth(i)
    local ip = bus:input():nth(i)
    op:disconnect_all()
    local rc = op:connect(ip:name())
    if rc ~= 0 then
      log("WARN connect", track:name(), op:name(), "->", ip:name(), "rc", rc)
    end
  end
  log("routed", track:name(), "->", bus:name())
end

local function db_to_gain(db)
  return 10 ^ (0.05 * db)
end

local function set_fader(route, gain_db)
  if not gain_db then return end
  route:gain_control():set_value(db_to_gain(gain_db), PBD.GroupControlDisposition.NoGroup)
  log("fader", route:name(), string.format("%+.1f dB", gain_db))
end

local function add_compressor(session, bus)
  local proc = ARDOUR.LuaAPI.new_plugin(session, "urn:ardour:a-comp#stereo", ARDOUR.PluginType.LV2, "")
  if not proc or proc:isnil() then
    error("could not load ACE Compressor (stereo) urn:ardour:a-comp#stereo")
  end
  local rc = bus:add_processor_by_index(proc, 0, nil, true)
  if rc ~= 0 then
    log("WARN add compressor rc", rc)
  end
  -- Light dialogue bus settings: gentle 2:1, soft knee, a little makeup.
  ARDOUR.LuaAPI.set_processor_param(proc, 0, 15.0)   -- attack ms
  ARDOUR.LuaAPI.set_processor_param(proc, 1, 120.0)  -- release ms
  ARDOUR.LuaAPI.set_processor_param(proc, 2, 3.0)    -- knee dB
  ARDOUR.LuaAPI.set_processor_param(proc, 3, 2.0)    -- ratio
  ARDOUR.LuaAPI.set_processor_param(proc, 4, -16.0)  -- threshold dB
  ARDOUR.LuaAPI.set_processor_param(proc, 5, 1.0)    -- makeup dB
  log("plugin", "ACE Compressor (stereo) on", bus:name())
end

local function add_limiter(session, master)
  local proc = ARDOUR.LuaAPI.new_plugin(session, "http://gareus.org/oss/lv2/dpl#stereo", ARDOUR.PluginType.LV2, "")
  if not proc or proc:isnil() then
    error("could not load x42-dpl stereo limiter")
  end
  local rc = master:add_processor_by_index(proc, -1, nil, true)
  if rc ~= 0 then
    log("WARN add limiter rc", rc)
  end
  -- Ports: 0 enable, 1 gain, 2 threshold, 3 release, 4 truepeak
  ARDOUR.LuaAPI.set_processor_param(proc, 2, -1.0)  -- threshold dB
  ARDOUR.LuaAPI.set_processor_param(proc, 4, 1.0)   -- true peak on => -1 dBTP
  log("plugin", "x42-dpl true-peak limiter -1 dBTP on", master:name())
end

function build_session(cfg)
  assert(cfg and cfg.session_dir and cfg.session_name, "CONFIG needs session_dir and session_name")
  local sr = cfg.sample_rate or 44100
  local range = cfg.range_samples or (sr * 8)

  log("backend")
  AudioEngine:set_backend("None (Dummy)", "", "")
  local start_rc = AudioEngine:start()
  log("engine start", start_rc)

  -- create_session fails if the directory already exists; the Python helper removes it first.
  local s = create_session(cfg.session_dir, cfg.session_name, sr)
  if s == nil then
    s = load_session(cfg.session_dir, cfg.session_name)
  end
  assert(s ~= nil, "create_session/load_session failed")
  log("session", s:name(), "sr", s:sample_rate())

  local master = s:master_out()
  assert(master and not master:isnil(), "session has no master bus")

  local dialogue_bus = add_bus(s, cfg.dialogue_bus or "Dialogue", COL.bus)
  add_compressor(s, dialogue_bus)

  local created = {}
  for _, spec in ipairs(cfg.tracks or {}) do
    local kind = spec.kind or "dialogue"
    local color = spec.color or COL[kind] or COL.dialogue
    local t = add_track(s, spec.name, color)
    if kind == "dialogue" then
      route_to_bus(t, dialogue_bus)
    end
    set_fader(t, spec.gain_db)
    created[spec.name] = t
  end

  add_limiter(s, master)

  local ok, err = pcall(function()
    s:set_session_range_is_free(false)
    s:maybe_update_session_range(Temporal.timepos_t(0), Temporal.timepos_t(range))
  end)
  if not ok then
    log("WARN session range", err)
  else
    log("range samples", range)
  end

  local saved = s:save_state("")
  log("save_state", saved)
  close_session()
  log("closed")
  return true
end
