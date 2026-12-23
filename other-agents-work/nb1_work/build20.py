import json,sys
sys.path.insert(0,'.')
from cast_data import C,EXTRA,INSP
from cast20 import PR,PREV,PAL
from tagged import T
ES=json.load(open('eleven_sessions.json'));V3=json.load(open('v3_sessions.json'));ST=json.load(open('v3_status.json'))
AL=json.load(open('aud_log.json'))
FLOW=ES['flow']
o=[]
w=o.append
w("""# 20 · Voice Casting Bible (v2: ElevenLabs-structured prompts, expressive v3 renders)

> **Status: DRAFT for Issac's review. Nothing here is in the build.** By New Bot 1 (writing lane), Dec 5, 2026 (t213u, revised by t216u). **Real voices are still not approved for the game:** the ElevenLabs clips below are *audition* clips so Issac can hear tone and pacing. The in-game placeholder stays Sims-style gibberish (see the gibberish note under each character). C17 (Mara take) and C09 (villains) stay open; both Mara takes are cast. **No Bryce.**
>
> **What changed in this revision (t216u):** every voice-design prompt was rewritten to ElevenLabs' recommended structure; every audition line now has a **tagged** version (v3 audio tags, ellipses, CAPS); all 27 clips were re-rendered on **Eleven v3** into `audio/auditions_eleven/`; exact tagged text, voice IDs and settings are logged in Part 4.

## Sources I followed (read Dec 5, 2026)

- **Voice Design prompting guide:** <https://elevenlabs.io/docs/creative-platform/voices/voice-design>. Recommended format: `Native <language>, <dialect>. <Gender>, <age>. <Quality>. Persona: <2 to 5 words>. Emotion: <2 to 3 adjectives>.` then 1 to 2 sentences on timbre, pacing and delivery. Pitfalls it lists: don't say "accent" when you mean intonation; avoid FX words (reverb, echo, phone, tape); name the language and dialect first. Quality words: *Studio quality* / *Excellent quality*. Longer, in-character preview text gives more expressive voices. **Guidance scale:** high for accent or tone accuracy, low when performance matters more than nailing the prompt. Voice Design is "experimental"; a Professional Voice Clone is the most consistent option.
- **TTS best practices, "Prompting Eleven v4 / v3":** <https://elevenlabs.io/docs/overview/capabilities/text-to-speech/best-practices>. v3 and v4 do **not** support SSML break tags. Control pauses with **ellipses (...)**, emphasis with **CAPITALS**, delivery with **square-bracket audio tags** (`[laughs]`, `[whispers]`, `[sighs]`, `[sarcastic]`, `[curious]`, `[excited]`, `[mischievously]`, `[snorts]`). Describe the *voice quality* in a tag ("[low, gravelly voice]") so it isn't read as a sound cue. Match tags to the voice: "a meditative voice shouldn't shout." Don't over-tag.
- **ElevenLabs plugin skills** `text-to-speech` and `creative-studio` (this bot's skill store): models (`eleven_v3` = highest emotional range), voice settings (stability low = more emotional range; style exaggerates; style applies to v2+), and "use `eleven_v3` when the script uses inline audio tags."
- **ElevenReader:** it is ElevenLabs' reading app, not a generation surface I can drive from here; I used the ElevenLabs creative tools (same company, same voice library).

## How the expressiveness was maxed (and what I could not set)

| Lever | What I did | Limit |
|---|---|---|
| **Model** | `eleven_v3` for all 27 clips (the tool also offers `eleven_v4`, which the docs call a "net upgrade", but also say tags may be *less performative* on v4 for Voice Design voices; v3 is the more theatrical choice for auditions). | |
| **Stability** | Wanted the most creative (lowest) setting, "Creative" on v3. | The `creative_generate_speech` tool **has no stability, style or speed parameter** (only voice, model, count). The clips were rendered at the voice's saved defaults. The settings in each character block are the **targets to set in the ElevenLabs UI/API** (`voice_settings`) for any re-roll or the production pass. |
| **Style / exaggeration** | Targets are 0.40 to 0.80 (higher for the comic characters). | Same tool limit. Style is a v2-class control; the v3 UI exposes only the Creative / Natural / Robust stability stops, so treat the style number as "use if the model honors it." |
| **Audio tags** | 1 to 3 tags per clip, matched to the character (palette per character below). Ellipses for pauses, CAPS for the stressed word. | Tags are text and cost credits (about 1 credit per character). |
| **Voices** | Premade library voices (no voice slots spent, no custom Voice Design generation yet). Voice Design prompts below are ready for when Issac wants a custom voice. | Free plan. The per-minute generation limit forced batches of 7 with a 60 s pause. |

## Part 1 · Casting summary (one line per voice)

| voice | age / energy | texture · pace · pitch | reference vibe | ElevenLabs stand-in (library voice) |
|---|---|---|---|---|""")
for c in C:
    k=c['k'];vn=ES['voices'].get(k,['',''])[1]
    w(f"| **{c['name']}** | {c['age']} | {c['texture'].split(';')[0]} · {c['pace'].split(';')[0]} · {c['pitch'].split(';')[0]} | {c['vibe']} | {vn} |")
for e in EXTRA:
    w(f"| **{e['name']}** | {e['age']} | (see Part 3) | {e['vibe']} | none yet |")
w("""
## Part 2 · The nine main voices""")
for c in C:
    k=c['k'];vid,vn=ES['voices'][k]
    pal,stab,sty,gs,spd=PAL[k]
    w(f"""
### {c['name']}
*{c['role']}*

| | |
|---|---|
| **Age and energy** | {c['age']} |
| **Accent / texture** | {c['texture']} |
| **Pace** | {c['pace']} |
| **Pitch** | {c['pitch']} |
| **Reference vibe (no real actor)** | {c['vibe']} |
| **Audio-tag palette** | {pal} |

**Audition lines: plain and tagged** (the tagged text is exactly what was sent to v3)

| # | plain | tagged (v3) | clip |
|---|---|---|---|""")
    for n,pl in enumerate(c['lines'],1):
        key=f"{k}_{n}"
        w(f"| {n} | {pl} | `{T[key]}` | `audio/auditions_eleven/{key}.mp3` ({ST[key][2]:.1f} s) |")
    w(f"""
**Voice Design prompt (ElevenLabs structure, {len(PR[k])} characters):**

> {PR[k]}

**Preview text for Voice Design** (in character, with tags, longer for expressiveness):

> {PREV[k]}

**Settings**

| where | setting |
|---|---|
| Voice Design | guidance scale **{gs}%** ({'higher: the dialect has to be right' if gs>=38 else 'lower: performance over prompt accuracy'}), loudness default, quality phrase *Studio quality* is already in the prompt |
| TTS (target, for re-rolls and production) | model **eleven_v3** · stability **Creative** (about {stab:.2f} on the numeric scale) · similarity 0.75 · style **{sty:.2f}** · speaker boost on · speed {spd:.2f} |
| TTS (what the clips were rendered with) | `eleven_v3`, voice defaults (the tool exposes no stability, style or speed) |

**Rendered with:** `{vn}` (`{vid}`) · flow `{FLOW}`.

**Gibberish (placeholder babble, for MELON):** {c['babble']}. **Rough local audition (edge-tts, Microsoft neural; free):** `{c['edge'][0]}`, rate {c['edge'][1]}, pitch {c['edge'][2]} → `audio/auditions_rough/{k}_1..3.mp3`.""")
w("""
## Part 3 · Supporting cast (prompt, preview text, one signature line; not rendered)

Same structure. Not rendered yet, to stay at about 27 clips. All of them are placeholders until Issac approves real voices.

| voice | signature line | Voice Design prompt | preview text (tagged) | settings (v3 target) |
|---|---|---|---|---|""")
for e in EXTRA:
    k=e['k'];pal,stab,sty,gs,spd=PAL[k]
    w(f"| **{e['name']}** | {e['line']} | {PR[k]} | {PREV[k]} | stability Creative (~{stab:.2f}) · style {sty:.2f} · guidance {gs}% · speed {spd:.2f} · tags: {pal} |")
w("\n**Gibberish for the supporting cast:**")
for e in EXTRA: w(f"- **{e['name']}:** {e['babble']}")
w("""
### Inspectors and the basement stages (file 16): one voice note each

| inspector | delivery | signature line |
|---|---|---|""")
for n,d,l in INSP: w(f"| {n} | {d} | {l} |")
w("""
Tag idea for all six inspectors: one tag per line at most (`[deadpan]`, `[flat]`, `[exasperated sigh]`, `[cheerful]`), no laughs; the humor is in the paperwork.

## Part 4 · Render log (Eleven v3, `audio/auditions_eleven/`)

All 27 clips: model `eleven_v3`, 1 generation each, flow `"""+FLOW+"""`, voice defaults. Status: completed. Credits are what ElevenLabs reported per clip.

| clip | voice | tagged text sent | secs | session | credits |
|---|---|---|---|---|---|""")
tot=0
for k in T:
    ch=k.rsplit('_',1)[0];vn=ES['voices'][ch][1].split(' - ')[0]
    s,cr=V3['sessions'][k];tot+=cr
    w(f"| `{k}.mp3` | {vn} | `{T[k]}` | {ST[k][2]:.1f} | `{s}` | {cr} |")
w(f"| **total** | | | | | **{tot}** |")
w("""
**Earlier plain renders (superseded):** before this revision I rendered 23 *plain* (untagged, default model) clips to the same flow. They are still in the flow for A/B comparison but were not downloaded (only `jules_1` is saved, in `audio/auditions_eleven_plain_v4/`). The tagged v3 set replaces them.

**Re-rolls:** none used. I cannot listen to audio on this box, so I could not judge "flat"; I only checked that every clip finished and that clip lengths fit the text (no clip is long enough to suggest the tags were read aloud). **Issac: flag any flat voices and I will use the one re-roll per character** (suggested fixes in the table below).

| if it sounds... | try |
|---|---|
| flat | add a second tag mid-line, push CAPS on the joke word, set stability to Creative and style to 0.7 in the UI |
| tag read out loud ("bracket laughs") | describe the quality instead: `[amused, warm voice]` rather than `[laughs]`; or drop the tag |
| too fast | add an ellipsis before the punchline, speed 0.9 |
| wrong age / wrong accent | switch the library voice, or run the Voice Design prompt above (3 previews per click, one voice slot when saved) |

## Part 5 · Rough local auditions (edge-tts), pacing check

Free Microsoft neural voices through `edge-tts` (installed in a venv at `/workspace/nb1_work/tts_venv`). Placeholders for pacing only; the ElevenLabs clips above supersede them.

| clip | voice | rate / pitch | secs | words | words per sec |
|---|---|---|---|---|---|""")
for k,v in AL.items():
    w(f"| `{k}.mp3` | {v[0]} | {v[1]} / {v[2]} | {v[3]} | {v[4]} | {v[5]} |")
w("""
## Open questions for Issac

1. **Which stand-ins survive?** The library voices are fine for auditions; for production the docs say a Professional Voice Clone is the most consistent. A custom voice needs a real person's recorded consent. Not requested.
2. **v3 or v4 for the final pass?** v3 is more theatrical; v4 follows tags more reliably and is the docs' default. Worth a side-by-side on Izack and the dean.
3. **Izack's lilt:** "faint Irish" is in the prompt as a dialect hint. Keep, or go fully neutral so he sounds ageless?
4. **COURT and Ines are both British women** at different ages (38 to 45, 52 to 58). Different enough, or move one?
5. **Mara A and B are one actor in two modes** (loud-crisp vs quiet). C17 decides which is kept.
""")
open('/workspace/nb1_work/20_voice_casting.md.tmp','w').write('\n'.join(o)+'\n')
print(len('\n'.join(o)))
