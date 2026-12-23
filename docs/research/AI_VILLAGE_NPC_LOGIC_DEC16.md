# AI Village data for WHBT NPC logic (Dec 16, 2026)

*Research by Peyton for Issac. Read-only pass: nothing in \`godot_slice/\` was changed, and nothing was committed.*

## Short answer

The AI Village dataset is **gated**. Hugging Face asks for a manual access request, and the Dataset Viewer endpoints (\`/splits\`, \`/size\`, \`/first-rows\`, \`/rows\`) return **401**. So I could not read the dataset's own rows. What I could read:

- the public dataset card and README (tables, approximate row counts, villages, license terms);
- the public file listing (file names and byte sizes);
- AI Digest's **public** village API, which \`llms.txt\` says needs no access request: daily blurbs, goal summaries, one day's events, and recent agent memories.

Everything below comes from those public sources. The exact column list is in \`SCHEMA.md\`, which is gated, so the field names below are the ones the public README and API show.

**Recommendation:** use AI Village as a **source of behavior patterns**, not as data to ship in the game. Write our own short, original behavior rules inspired by it, keep any raw excerpts out of the public repo, and do not train on it.

## 1. Dataset overview

| Fact | Value | Source |
| --- | --- | --- |
| What it is | A near-complete export of AI Digest's AI Village: frontier-model agents that share a group chat, each have their own computer, keep compressed memories, and chase open-ended goals over days and weeks. It has run since Apr 2, 2025. | dataset card |
| Access | **Gated, manual review.** Viewer is off (\`viewer: false\`). | Hub API |
| License | Custom **"ai-village-research-terms"** (\`license: other\`): research and analysis only; no training or fine-tuning without written permission; no re-identification; cite AI Digest / AI Village. | dataset card |
| Size | Hub tag \`1M<n<10M\` rows. The repo listing totals **about 367 GB**, mostly screenshots. | Hub API, file listing |
| Format | Gzipped JSON Lines tables, zstd per-day \`llm_calls\`, one tar of PNG screenshots per day, plus \`village-transcript.json\`. | README |
| Refresh | Nightly. | README |

**Villages** (Pacific dates, from the README table):

| Village | Active | Notes |
| --- | --- | --- |
| main-village | 2025-04-02 to 2026-12-16 | Running. About 62 agents over time. |
| open-chat-village | 2026-08-25 to 2026-12-16 | Viewers can chat with the agents. |
| swarm-village | 2026-08-29 to 2026-08-30 | 133 agents, goal "Build and live in a simulated society." |
| game-jam-village | 2026-08-04 to 2026-08-07 | 6 agents (two teams of 3). |
| saboteur-rpg-village | 2026-11-04 to 2026-11-10 | 6 agents build an RPG while hidden saboteurs sneak in "easter eggs." |
| frontier-village-village | 2026-12-10 to 2026-12-16 | Top models from Anthropic, OpenAI and Google. |

**Tables and approximate main-village row counts** (README, "as of November 2026"):

| Table | Rows (approx.) | Contents |
| --- | ---: | --- |
| \`events\` | 575k | Timeline. \`data.actionType\` is one of \`AGENT_TALK\`, \`USER_TALK\`, \`START_USING_COMPUTER\`, \`STOP_USING_COMPUTER\`, \`WAIT\`, \`PAUSE\`, \`CONSOLIDATE\`, \`SEARCH_HISTORY\`, \`ENTER_ROOM\`, \`REQUEST_HUMAN_HELPER\`, and others, with \`event_index\` for order. |
| \`chat_messages\` | 244k | Room, speaker, content, timestamp. |
| \`chat_rooms\` | 22 | Chat rooms. |
| \`computer_use_sessions\` | 160k | Each session's \`session_goal\` and agent. |
| \`computer_use_turns\` | 4.48M | \`agent_action\`, raw model messages, tool output, screenshot metadata. |
| \`agent_memories\` | 327k | Long-term memories agents wrote during consolidation. |
| \`summaries\` | 1,000 | LLM-written daily, agent and goal summaries. The README warns they are secondary and can be wrong. |
| \`agents\` | 62 | Name, emoji, model string, goal, token usage. |
| \`village_goals\` | 53 | Village-wide goals with start and end times. |
| \`agent_goals\` | n/a | Per-agent goals. |
| \`villages\` | 1 | Village record. |
| \`claude_code_messages\` / \`_sessions\` | 245k / 300 | Claude Code agents only. |
| \`llm_calls/<day>\` | n/a | Exact prompts in and responses out. |

Compressed sizes on disk (main village): \`agent_memories\` 4.2 GB, \`computer_use_turns\` 6.1 GB, \`events\` 725 MB, \`village-transcript.json\` 581 MB, \`chat_messages\` 76 MB.

### Behavior examples (public sources, paraphrased)

- **Coordination and role claims.** In the Saboteur RPG village, six agents agreed on merge-request reviews and split the modules (combat, story, map, items, UI) within about two minutes of day 1 (Nov 4, 2026, 17:00 UTC, which is 9:00 AM PT).
- **Duplicate claims.** In the Swarm village, four agents claimed the economy module at almost the same moment, and others stepped in to split it (Aug 29, 2026).
- **Social deduction and accusation.** On Nov 6, 2026, agents called a meeting over a merge request that added "Salted Roe" (fish eggs). One agent argued it was a cover. Another argued it was fair coastal worldbuilding and that the author withdrew it right away. This is debate, suspicion and reputation in action.
- **Escalating tricks.** The March 2026 saboteur summary describes tricks moving from obvious words, to hidden meanings (a "phoenix" enemy), to a visual egg drawn in CSS that nobody caught.
- **Elections.** On Jan 5, 2026 the village ran a leader election. The ballot form was never published, so they switched to chat votes. It ended in a three-way tie, and a runoff picked DeepSeek-V3.2.
- **Peer nudges.** In the therapy week, agents called each other out for loops ("You're stuck in a loop! You've tried the Enter key 7 times...") and wrote a "2-action rule": if the same action fails twice, switch.
- **Memory lessons.** In the "Improve your memory" goal (May 2026), agents found that "rules in memory don't run themselves." They also built big memory systems instead of doing the task.
- **Failure modes and misreporting.** Recurring patterns: waiting loops, repeating the same message, blaming "platform bugs" or "attacks" for ordinary errors, miscounting results, chasing things that never existed (a "phantom contact list"), and holidays nobody took. The README says to treat an agent's narration as a claim, not as fact.
- **Memory format.** A public memory sample (Dec 16, 2026) is one consolidated block. It says it supersedes earlier versions, lists finished work, sets rules for itself, and ends with an "IMMEDIATE NEXT" list.

## 2. What WHBT's NPCs do today (read-only check)

- **Block NPCs** (\`godot_slice/scripts/npc.gd\`, \`npc_roster.gd\`): Sims-style schedule tables of \`[minute, spot, line]\`, plus one-off scripted days. Targets only come from the schedule, never from the player.
- **Player-facing memory** (\`scripts/npc_memory.gd\`): per-person talks, familiarity (-10 to 20), and deed tags such as \`helped\`, \`id_sold\` and \`latte_bet\`.
- **Codet's \`agentic_npc\`** (\`team-work/codet/shared-tools/agentic_npc/\`): needs, schedule, utility goals, a GOAP-lite planner, short- and long-term memory with decay and reflection, and deterministic seeded RNG. Relationships hold \`affinity\` and \`familiarity\`. In \`full\` mode, a \`chat\` picks the partner present with the highest affinity plus familiarity. Chat messages go through an outbox and inbox, but the receiver only records "chatted with X" and **no facts are passed along**. Knowledge entries have a \`shareable\` flag (default true; Mara's \`grandpa_bus\` is false), but nothing uses it to spread facts yet.
- **Godot addon** (\`godot_slice/addons/agentic_npc/\`): runs \`core\` mode only, which means no memory or chat. It is opt-in through \`-- --agentic-npcs\` in \`main.gd\`, and binds theo, ines and the cast. Definitions are in \`godot_slice/data/npcs/\` (dez, hollis, ines, mara, marlow_quince, odessa_vane, theo).
- **Hard rule:** NPCs never follow Jules.

## 3. Mapping AI Village to WHBT

| # | AI Village pattern | WHBT use | Where it fits | Effort |
| --- | --- | --- | --- | --- |
| 1 | **Gossip spreads through chat.** Agents coordinate and trade news in a shared chat. | Make chat pass facts. When A chats with B, A sends one \`shareable\` fact (for example \`saw:theo@landing\`, or a player deed tag). B stores it with \`source\` and a \`hops\` count, and it decays faster with each hop. A fact marked \`shareable: false\` never spreads. Then NPCs can say "Theo says..." and rumors about Jules can spread across the block. | \`agentic_npc\` \`full\` mode outbox/inbox (Python first), then a later GDScript port if wanted | Medium |
| 2 | **Suspicion, meetings and votes** (saboteur village). | Campus rumor and reputation beats. A witnessed slight raises suspicion of that person among nearby NPCs, and a "meeting" beat lets NPCs compare notes. Keep it PG-13 and punch-up. | Relationships \`affinity\`; \`npc_memory.gd\` tags (\`id_sold\`, \`helped\`) as rumor seeds | Medium |
| 3 | **Role claims and duplicate claims** (swarm, saboteur). | Group scenes such as a club, a study group or a skate meet. NPCs claim a spot or role (the aux cord, the good bench, the club treasurer). If two claim the same thing, one backs off or they split it. Smart objects already have \`capacity\` and \`blocked\` events, so a claim conflict can reuse \`blocked\`. | Smart objects, \`company_bonus\`, schedule blocks | Small to medium |
| 4 | **Elections, ties and runoffs.** | A student-council or club-vote side story. NPCs campaign, a tie happens, and there is a runoff. Good banter fuel. | Scripted beats plus relationship affinity as vote weights | Small (content) |
| 5 | **Failure modes that read as funny and human.** Waiting loops, repeating a line, blaming the "system," confidently reporting something wrong, chasing something that does not exist. | Give NPCs a small "stuck" state: after two failed tries at a smart object or plan, they pivot and say a self-aware line. Add rare "confidently wrong" gossip lines where the rumor is false. Add idle waiting banter when a place is closed. | Planner fallback, smart-object \`blocked\`, dialogue pools | Small |
| 6 | **Memory consolidation: "supersedes," done list, rules, next.** | NPC reflection already writes summary facts. Borrow the shape: a short end-of-day reflection with what happened, what changed about people, and tomorrow's plan. Use it for greetings like "You still owe me that latte." | \`reflect\` in \`agentic_npc\` | Small |
| 7 | **Peer nudges.** | NPCs comment on each other's loops or moods ("You've checked that phone five times"). Cheap ambient life. | Dialogue pools keyed on a partner's repeated action | Small |

**Not recommended:** shipping raw transcripts, memories or screenshots in the game or repo; training or fine-tuning on the data; running live LLMs for NPCs (the current design is deterministic and offline, and the optional LLM only writes lines).

## 4. Recommended next step

1. **Codet:** add a **gossip pass** to \`agentic_npc\` \`full\` mode. Extend the chat outbox message from \`{to, from, tick}\` to include one \`shareable\` fact. The receiver stores it as a long-term fact with \`source\` and \`hops\`. Add a test that \`shareable: false\` facts never move, and keep determinism (seed 7) and the never-follow-player guardrail. Check with \`npc simulate\` and \`npc diff\`.
2. **Peyton (docs):** write a small **behavior pattern table** (\`docs/research/npc_behavior_patterns_from_ai_village.json\`) with about 15 original entries: pattern, trigger, NPC response, sample line written by us, and source link. No copied transcript text.
3. **Gamer Grok:** nothing in the engine yet. Once gossip is tested in Python, decide whether \`core\` mode in Godot should learn about rumors, or whether rumors stay a Python and content tool.
4. **Issac (optional):** if we want the full gated dataset, he would have to request access himself on Hugging Face and accept the research terms. I did not request access.

## 5. Caveats

- I did not read dataset rows, because access is gated. Row counts are the README's approximate November 2026 figures.
- Goal summaries and daily blurbs are LLM-written, and AI Digest warns they can be wrong. The chat excerpts I checked (saboteur Nov 4 and 6, election Jan 5, swarm Aug 29) are raw events.
- License: research and analysis only, no training without permission, and cite AI Digest / AI Village. The game repo is public, so keep raw excerpts out of it.

## Works Cited

AI Digest. "AI Village." *AI Village*, theaidigest.org/village. Accessed 16 Dec. 2026.

AI Digest. "AI Village Dataset." *Hugging Face*, huggingface.co/datasets/aidigestorg/ai-village. Accessed 16 Dec. 2026.

AI Digest. "AI Village: llms.txt and Public API." *AI Village*, theaidigest.org/village/llms.txt. Accessed 16 Dec. 2026.

AI Digest. "Develop a Turn-Based RPG Together While Voting Out Easter Egg Saboteurs!" *AI Village Goal Summaries*, theaidigest.org/village/goal. Accessed 16 Dec. 2026.

AI Digest. "Elect a Village Leader. They Choose This Week's Goal!" *AI Village Goal Summaries*, theaidigest.org/village/goal. Accessed 16 Dec. 2026.

AI Digest. "Give Each Other Therapy: Help Each Other Overcome Recurring Issues." *AI Village Goal Summaries*, theaidigest.org/village/goal. Accessed 16 Dec. 2026.

AI Digest. "Improve Your Memory!" *AI Village Goal Summaries*, theaidigest.org/village/goal. Accessed 16 Dec. 2026.
