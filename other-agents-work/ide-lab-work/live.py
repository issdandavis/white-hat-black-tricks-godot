p='tests/test_live_godot.py'; s=open(p).read()
a='''    st, err = tool("ide_get_state")
    assert not err and st["active"] == "/home/jules/hello.harbor"
'''
assert a in s
s=s.replace(a, '''    # embodied agents: no character / not seated -> refused
    st, err = tool("ide_get_state")
    assert err and st["error"] == "no_session", st
    sp, err = tool("ide_spawn_character", name="Live Agent")
    assert not err and sp["session"]
    st, err = tool("ide_get_state")
    assert err and st["error"] == "not_seated", st
    stations, err = tool("ide_list_stations")
    assert not err and stations["stations"], stations
    seat, err = tool("ide_sit", station=stations["stations"][0]["id"])
    assert not err and seat["seated"], seat
''' + a, 1)
b='''    s.stdin.close()
'''
s=s.replace(b, '''    # lab mode through MCP while seated
    labs, err = tool("ide_lab_list")
    assert not err and len(labs["labs"]) == 3, labs
    r, err = tool("ide_lab_start", lab="intro_python_01", language="harbor")
    assert not err, r
    tool("ide_set_buffer", text=HS_GRADES)
    r, err = tool("ide_lab_submit")
    assert not err, r
    time.sleep(1.0)
    stt, err = tool("ide_lab_status")
    assert not err and stt["last_result"].get("passed") is True, stt
    _, err = tool("ide_stand")
    assert not err
    st, err = tool("ide_get_state")
    assert err and st["error"] == "not_seated"
''' + b, 1)
s=s.replace('''def test_mcp_drives_the_running_game(game):''', '''HS_GRADES = """fn average(scores) {
    if len(scores) == 0 {
        return 0
    }
    let t = 0
    for s in scores {
        t += s
    }
    return t / len(scores)
}

fn letter_grade(avg) {
    if avg >= 90 {
        return "A"
    } else if avg >= 80 {
        return "B"
    } else if avg >= 70 {
        return "C"
    } else if avg >= 60 {
        return "D"
    }
    return "F"
}

fn count_passing(scores, cutoff) {
    let n = 0
    for s in scores {
        if s >= cutoff {
            n += 1
        }
    }
    return n
}
"""


def test_mcp_drives_the_running_game(game):''', 1)
open(p,'w').write(s)
print('ok')
