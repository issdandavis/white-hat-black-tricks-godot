# Deke Harlan\*: voice notes [NEW]

> **PENDING ISSAC'S REVIEW.** New Bot 1 (writing lane), Dec 9, 2026. Format follows `docs/writing/20_voice_casting.md`. Real voices are not approved for the game; this is an audition spec only.

## Two modes, one voice
- **On air ("the big voice"):** warm, bright, late-night-radio smooth, with a smile you can hear. He leans into the mic and stretches a word for drama ("Goooood evening, Harbor").
- **Off air (library, hallway):** the same voice turned down. Quicker, a little shy, and he starts sentences twice. The joke is that the big voice is a costume he puts on with the headphones.

## Rhythm
- Radio cadence: short openers, then a pause, then the punchline. He uses ellipses as "dead-air" beats, never as sadness.
- He ends segments on a rising, inviting note, as if he's waiting for a caller.
- Quiet beats (the Night Roll) drop to a plain, slow read with no smile and no tag on the sad line.

## Pet words and habits
- "Harbor!" as a greeting to the whole town.
- "Copy that" (space-crew talk).
- "Caller..." even when nobody called.
- Call signs: he says them like a title, with a tiny pause before them ("you are now... Sofa Wrangler").
- "Stay up with me" as a sign-off.

## What he never says
- No curse words. No "vibe", no memes, no brand names (per the voice review, `19_voice_review.md`).
- Never says "Respect." (Theo\*'s word) or "Mostly." (Ines\*'s tic).
- Never narrates a dark moment. The Night Roll has no joke on it.
- Never explains how anything was hacked.

## Voice table

| | |
|---|---|
| **Age and energy** | 21 to 26; on air, warm and showy; off air, gentle and a bit shy |
| **Accent / texture** | General American; smooth, rounded, a little breathy, close to the mic like a late-night host |
| **Pace** | on air 1.0x with dramatic pauses; off air 1.05x with small restarts |
| **Pitch** | mid-low; lifts on "Harbor!" and drops on the Night Roll |
| **Reference vibe (no real actor)** | a late-night radio host broadcasting to a town of three people and a moth |
| **Audio-tag palette** | [warm, smooth] [playful] [dramatic] [mischievously] [chuckles] [shy] [softly] [sincere] [whispers] |

## ElevenLabs Voice Design prompt (ElevenLabs structure, same format as file 20)

> Native English, American (General American). Male, 21-26. Studio quality. Persona: cozy late-night college radio host. Emotion: warm, playful, inviting. Smooth, rounded, slightly breathy timbre, close to the mic. Relaxed radio cadence with theatrical pauses before a punchline, rising at the end of a line as if waiting for a caller; off air the same voice turns quieter and a little shy.

**Preview text for Voice Design** (in character, tagged, long for expressiveness):

> [warm, smooth] Goooood evening, Harbor! [playful] This is Deke, coming to you live from the top of the Student Union, where it is three in the morning and the moths have opinions. [chuckles] Caller, are you there? ...No? [mischievously] Then I'll just give you a call sign anyway. You are now... [dramatic] SOFA WRANGLER. [shy, off-mic] Wait, did I leave the mic on? [softly] ...Stay up with me.

**Settings (targets, same conventions as file 20)**

| where | setting |
|---|---|
| Voice Design | guidance scale **30%** (performance over prompt accuracy; no dialect needed), loudness default |
| TTS (target) | model **eleven_v3** · stability **Creative** (about 0.20) · similarity 0.75 · style **0.70** · speaker boost on · speed 1.0 |

## Three lines tagged for Eleven v3 (maximum expressiveness)

| # | id | plain | tagged (v3) |
|---|---|---|---|
| 1 | `deke.radio.01` | Good evening, Harbor! It's three in the morning, and if you're hearing this, you're either studying, or you're me. | `[warm, smooth, close to the mic] Goooood evening, HARBOR! [playful] It's three in the morning, and if you're hearing this... [chuckles] you're either studying, [mischievously] or you're ME.` |
| 2 | `deke.booth.03` | You wrestled a couch up a staircase? Caller, I have your call sign. You are now... Sofa Wrangler. | `[delighted, building] You wrestled a COUCH up a staircase? [playful] Caller, I have your call sign. [dramatic pause] You are now... [mock-heroic, projecting] SOFA WRANGLER!` |
| 3 | `deke.nightroll.01` | Three A.M. The Night Roll. These are the people keeping the lights on tonight. | `[softly, sincere, slow] Three A.M. The Night Roll. [gentle] These are the people... keeping the lights on tonight.` |

**Clips:** see `note.md` for whether the optional ElevenLabs render ran.

**Gibberish (placeholder babble, for MELON):** smooth onsets d l m n r w + ah oh oo; rolling, medium pace; lifts at the end of a phrase.
