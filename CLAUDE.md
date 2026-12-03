# The Keeper — project brief for Claude Code

A moral-choice horror game about a lighthouse keeper, played with left/right drag choices. Everything ships as **one self-contained file: `index.html`** (HTML + CSS + JS, about 190 KB). No build step.

**Dev tools (never ship):** `tools/storymap.html` is the story map: open it in Chrome/Edge, click *Open project folder*, pick this folder. It shows every night as a tree of beats → conditions → choices → lines, lets you edit any line in place and saves back into `index.html` (it re-parses before writing). It also runs convention checks (choice keys missing from `PHR`/`LBL`/`TEL_KEYS`, flags set but never read) and holds the plan for nights 1–7 in `story-plan.json`. It loads the acorn parser from jsdelivr, so it needs a network connection.

**Story spine (dev only):** `tools/spine.html` is the high-level map of the plot: five nights × five threads (Ellis & Crane, Moss, the lamp & oil, the wife, real-or-in-his-head), every major decision with what it causes, dashed links for what comes back later, the endings map, and a "Loose ends" list. Data lives in `NIGHTS`/`LANES`/`SPINE`/`ENDINGS`/`LOOSE` at the top of its script: **update it whenever the story spine changes.** The user marks cards keep / change / cut / unclear and writes notes there; "My notes" gives a markdown list to paste into the chat. Treat those notes as design input.

## Where it runs

- **Live:** a claude.ai artifact. Title "The Keeper", slug `556b2456-0170-485e-b4f6-e28e8d869a78`, https://claude.ai/artifact/BYmwpg4zQxVnZP2iNcjdDH (private to the owner until shared).
- **Locally:** just open `index.html`. Without the claude.ai runtime it falls back to `localStorage`. The live Claude scene then uses its built-in fallback, and the board only shows your own run.
- **Runtime APIs** (inside claude.ai only), reached through `window.claude.use(...)`:
  - `db`: documents `keepers/<uid>` (one run per user), `config/art` (look settings) and `artimg/<slot>` (uploaded portraits)
  - `user`: profile names
  - `sample`: the live mid-night scene, at quick tier
- **Declared capabilities** (must stay in sync if you add storage paths):
  - db rules:
    - `keepers`: read view, write owner
    - `keepers/{self}`: write interact
    - `config`: read view, write owner
    - `artimg`: read view, write owner
  - `sample`
  - `user` with scope `profile`
- **Publishing a new version:** use the claude-artifacts MCP tools if this Claude Code session has them: `get_artifact`, then `publish_files` with the slug, `base_version` = current version and mode `patch`. Otherwise, open a claude.ai chat and ask Claude to publish `index.html` to that slug. Never publish `dbg.html`.

## Map of index.html (search for these section comments)

| Section | What lives there |
|---|---|
| `/* VOICE ...` | Writing rules: terse, cold, second person, until the keeper turns around |
| `state` | `fresh()` defines `S`, the run state. `V` is per-frame visual state |
| `audio` | WebAudio `snd.*` (thud, tick, sting, thunder, drone, rope, splash...) |
| `drawing: lit in grayscale...` | Scenes: `sky`, `seaBase`, `tower`, `rocks`, `coveScene`, `inside`, `face`, `book`, `pickScene`, `rosterScene` |
| `people: cut-paper silhouettes` | `FIG` (each person's poses as primitive lists), `KEYES` (the keeper's eyes per moment), `sil()` (draws primitives + rim light), `figure(who,pose,x,y,s,opts)`, `PALE`, `seaPerson`, `aftermath` (wreck wood, flare, bell, relief keeper), `roomState()` + `stove`/`door`/`coatHook`/`stairs`/`photo` |
| `two colours` | `thresholds()` (pattern/coarse/halftone/lines/hatch/grain/none), `dither()` (levels, gamma, clarity, tone steps, outlines), `duo()` (palette + red) |
| `text + choice UI` | `KEYW`/`keySegs`/`keyHTML` (key-word colouring), `typeOut`, `say`, `sayBig`, `choose({prompt,left,right,timer,hint})`, `cut(scene)`, `hourChip`, `mark`, `later`, `whisper` |
| `the Art Desk` | Owner-only side panel: `LOOKS`, `PRESETS`, `CFG`/`DEF_CFG` (incl. `key` colour), scene preview (`DESK_VIEWS`), player-portrait uploads (`processImg`) |
| `store` | `initStore`, `saveState` (with telemetry), `loadKeepers`, `count()` for shared stats |
| `live scene (generated)` | `genLive` (Claude prompt: left = DOMINANCE, right = TRUTH), `FALLBACK`, `validLive` |
| `what he keeps close` | `ITEMS` (gaff, knife, finger, pistol, fat, laudanum), `drawItem`, the picker, hidden greed |
| `who keeps watch` | Friends roster, telemetry `TEL`/`telLine`/`telChoice`/`TEL_KEYS`, the board `showBoard`, `superlatives` |
| `Night 1` | `play()`: the whole first night |
| tracks | `belief()`/`BELIEF` (inside − / outside +), `stance()`/`TALK_KEYS`, `brut()`/`BRUTAL`, `S.refuse` (silence), `back()` (the "This came back" ledger), `talk()` (every night's talk, with silence) |
| `Night 2` | `play2()`: the survivor holds the light (cove, collapse, the spilled oil, two boats) |
| `Night 3` / `Night 4` / `Night 5` | `play3()` (Moss holds the light), `play4()` (the thing holds it: `burnHour`), `play5()` (the cup, `climbSteps()`, the gallery) + `ENDINGS`, `epiFor`/`acts`, `endingFor()`, `goFree()`. Helpers: `dawnOil`, `endNight`, `talkOpen`, `recap`, `WPN`, `mossAlly` |
| five nights | `NIGHTS`, `NIGHT_KEYS`, `PLAY`, `startNight(n)`, `doneN()`; `S.night` = night being played, `S.nd` = last finished |
| `end: the dawn ledger` | `showEnd()`: the night in 3 lines, rare choices, logbooks; after night 5 the ending, what he came to believe (`the monster was real` / `only in his head`), `nightLine(n)` (one plain sentence per night: who held the light, what you did) and `spectraHTML` (you among the keepers). The board: ending counts, the four scales (Mercy, Speed, The monster, Voice), and `deeds()` = your rarest choices against other keepers, all nights. **Wording rule:** say "the monster is real" / "the monster is in his head", never inside/outside. |

### Conventions

- **Choices** are stored as `S.c[key] = value`, and they make a run resumable: every block is guarded by `if(S.c.key===undefined)`. Call `saveState()` after each one.
- `S.f` holds story flags (`drugged`, `both`, `sided`, `gunKill`, `ringsea`, `relief`...). `S.trust.{ellis,crane}` tracks trust. `S.oil` is in tins, and 6 are needed for a night. `S.survivor` is `'ellis'|'crane'|null`.
- `chain('...')` adds a cause-and-effect line for the dawn page: `S.chain` for night 1, `S.chain<n>` after.
- **The story follows `beat-sheet.md`** (built Nov 2026). Each night someone else holds the light (you, the survivor, Moss, the thing, the keeper alone); 2 small choices, 1 BIG belief choice, the talk. 3:12 is gone. The lamp weakens: 5, 4, Moss's hidden ration, 0 (burn things), 2.
- **The talk:** every night ends with it, via `talk()`. Left = **voice** ("I am only your own voice"), right = **beast** ("I am the thing outside"), timer = **silent**. Keys `why`, `n2why`, `n3talk`, `n4talk`, `n5cup`. `S.refuse` counts every timed-out choice.
- **BIG choices move belief** (`BELIEF`): `log` (truth −/lie +), `n2oil` (me −/him, thing +), `n3report` (sign −/refuse +), `n4wife` (guilt −/warn +). The talks add ±1.
- **Each night starts with `previously()`**: who is on the rock, who is gone and why, in plain words. Hidden truths are revealed with a `mark` ("You were right/wrong about the oil").
- **The talk** (`talk()`): he first quotes your slowest or fastest choice of the night (`timingLine`), then you answer, he replies, says how many other players answered the same, and argues back: *Insist* doubles the answer in `belief()`, *Back down* cancels it (`S.c[key+'x']`).
- **Player style:** `MEAN` scores every choice (m mercy/cruelty, d the light/people, h honesty, c control). `styleOf` puts a keeper in a quadrant (The Saint, The Dutiful, The Tyrant, The Wolf); `character()` adds honest/liar, in control/lets things happen, quick/slow. The board has a summary row and tabs: Styles (2×2 grid), Choices (who chose what, with faces), Scales, Keepers, Numbers.
- **Endings are shown:** scene `gallery` (`endScene`) draws still shots per beat via `V.endShot` (confront, strike, strike2, fallen, burn, ash, leash, eaten, empty, rail, hold, fell, sink, stairs, stairsAfter). Poses `FIG.keeper.stand` (arm: down/strike/raise/hold/rail), `FIG.beast.kneel`/`lie`, `weaponIn`, `gore`. Brutal endings show the kill in several shots. The monster stays a silhouette.
- **Ending shots added:** grab, eaten (legs out of its teeth, blood), fall1/fall2 (the fall past the tower, the body on the rocks). Whoever survives speaks last: the keeper on his face (`face`), the monster on its own close-up (scene `mface`). `ENDING_SURVIVOR`. The final page shows the most telling shot (`V.endImg`, captured from the canvas), three meters (belief, cruelty, style) and colour-coded nights; the board's Numbers tab ranks every metric against the other keepers (`compareHTML`).
- **Who is asking:** every choice shows a speaker line above its prompt (`choose({...,ask})`). Default "You decide for the keeper"; talks use "The keeper asks you"; people use "Moss asks the keeper" etc. Prompts say plainly what the choice is about; option subs say what happens.
- **Ellis and Crane (Nov 2026):** Crane is Ellis's uncle; Crane's son was the first to go under in the wreck. That grief is why Crane stabs Ellis. You walk in on it (Crane kneels on Ellis, pose `FIG.crane.kneel`, `V.kneelHold`): *Look away* (`fight=side`) or *Stop Crane* (`kill`). The gaff is called **the boat hook** in player text (the key stays `gaff`). The rope is torn away after the first rescue (`V.ropeGone`), and the wreck is drawn snapped in half (`wreck()`, `V.wreck`).
- **One start for everyone:** the item picker and hidden greed are cut. Every keeper carries `KIT` = boat hook, flensing knife, her finger (said in the intro). Pistol, fat and laudanum code stays but is never reached. The 2:30 beat is now a real choice for everyone (listen/search, listen/steal key, read/watch). With Crane's key, *Take the box* replaces *Cut it from his hands*.
- **Pushback per night:** `PUSH[night]` = [if you said "in his head", if you said "real"], each quoting that night's events. **Silence** gets a keeper reaction that grows each time ("When you are quiet, it is quiet too."), seeding the free ending.
- **The best ending is earned, not waited for (Dec 2026):** on the gallery (every ending except butcher) the keeper asks "Are you still with me?": *Let him go* / *Stay with him*. Let him go works only if `facing()` ≥ `READY` (3 of 4 `FACING` moments: logbook truth, guessing the oil right, asking Moss, going down to his wife); otherwise the card says "Locked" with his count and the run goes on to the belief ending. The timer there, and in the later ending choices, = `goTaken()`, the new ending **It Takes Him** (`taken`). Silence in the talks is a voice, not the way out.
- **His hand (Dec 2026):** every dawn page has "His logbook" (`logbookHTML`) written in a hand that shows how far he is slipping. `slip()` = cruelty×.35 + belief beyond ±1 ×.6 + climb wounds×.6 → `slipLvl()` 0 steady · 1 uneasy · 2 slipping · 3 breaking. Steady: neat lines, a small tower sketch, and what he readied for night 5 (`HAND_PREP`). Slipping/breaking: words tilt and repeat, crossings-out, margin drawings (eye, tally, the thing, "YOU", spiral), ink blots. A keeper who faced the truth (`facing()`) starts writing to you (`HAND_AWARE`). Night 1's entry is the logbook you chose. Diegetic only: no bars.
- **Survivor grief:** `griefLine(n)` adds one line to the intros of nights 2–4 (Crane's son, Ellis's family; robbing or burying the body on night 2 changes night 3's line).
- **Night 2's drowned body** is the one *you* let drown (Crane with his box, Ellis, or Crane's son after a double rescue), plus a line on how many other keepers let him drown too.
- **Choice cards can show an item icon:** `choose({left:{...,icon:'gaff'|'knife'|'pistol'}})`, drawn with `drawItem`.
- **Player style:** `MEAN` gives every choice a counterweight. `styleCut()` places a keeper at fixed cuts (m < −1.5, d > 1; random play spreads ~13–35% per style), or at the median of all keepers once there are 10 or more.
- **Moss is "your replacement"** in player-facing text (never "relief"). If you save the fishing boat, he turns back and comes again in daylight on day 3 (said at both points).
- **Consequence chips:** after every choice, `cqShow` diffs a snapshot (`cqSnap`: oil, trust, cruelty, belief, silence, who is gone) and shows short chips like "+2 oil", "Moss trusts you less", "Cruel", "Monster: real". State changes must happen right after the choice (before the first `await`) to show up.
- **Keeper whispers:** one per night at the big choice (`whisper(...)` before the logbook, the spilled oil, the report, the wife, and the climb).
- **Plain text rule:** short sentences, say what happens, names over pronouns when unclear, no riddles. Night 1 was rewritten to this rule (Nov 2026).
- **Timing remarks** in the talk only when they mean something: under 1.5s ("You did not even hesitate") or over 10s ("I felt you hesitate").
- **The wife** gets one trace per night: N1 her photograph, N2 the dream, N3 the Board's file (lost on the MARGARET within sight of this light), N4 on the rocks.
- **The final page** ends with "What could have been": every ending, how to reach it, and how many other keepers got it.
- **Payoffs:** call `back('...')` when an earlier choice comes back; the dawn page lists them under "This came back". **Wording (Dec 2026):** plain cause and effect, "Because you … on night N, …" (or "The truth about night 2: … You guessed right."). Climb steps record both help (`pay`) and misses ("It caught him: …"). Hidden truths: `S.f.oilTruth` (night 2, revealed night 4).
- **The climb** (`climbSteps`): 4 timed steps; left = careful (passes only if what was planted is there), right = desperate (costs a wound), timer = fail. Two fails = `stairs` ending.
- **Endings** (`endingFor`, on `belief()`): |belief| ≤ 1 = fight; `brut()>=BRUTAL` → outside: butcher, inside: puppet; else outside: sane, inside: devoured. Earned *Let him go* = free; the final timer = taken. Two climb fails = stairs. Epilogues name your acts (`epiFor`). The board shows each friend's ending, traits, the most common ending, most brutal and most silent.
- **The lamp is upstairs.** Scene `lamp` (`lampRoom`) shows the lens and the tank (one mark per tin, the dawn line at 6). `pour(n)` cuts up and tips tins in; `gain`/`spend` flash a key-coloured note under the HUD. In the room, the lamp is the light falling down the stairwell; the table light is just a lantern.
- **Amber in the picture:** whatever the line on screen mentions (`HOTK` maps key words to objects) is printed in the key colour in the scene: `hotDraw(key, fn)` with the same geometry, `paintHot` after dithering. New objects should call `hotDraw`.
- **Name tags:** every person on screen carries a tag (`figure(...,{tag})` / `tag()`), synced to `#tags`. Moss stands behind the table; survivors sit; the dead lie on the floor.
- **Shared stats:** each new choice key needs entries in `PHR` (a phrase like "burned her photograph") and `LBL`. Add the key to `TEL_KEYS` if it's a real choice, so timings line up.
- **People are silhouettes, not portraits.** One ink shape per person (head, neck, shoulders in one outline). Who: the outline (Ellis thin with a flat cap, Crane broad with beard and sou'wester). What happened: the pose (`sit`, `sleep`, `lie`, `sea`, `under`, `stand`) plus props. Against the lit wall they are ink with a rim of light; against the dark (sea, floor, cove) they are `PALE`. The keeper's close-up is a backlit bust; his mood is only his eyes (`KEYES`). To add a person or pose, add primitives to `FIG`.
- **The picture follows the state.** `roomState()` derives the room from `S` (who sits, who lies on the floor, stove lit or cold, coat on the door or on him, door open + rope, box his/yours/open/fingers, key, cup, logbook, torn stair, pistol aimed), so resumed runs look right. When a new choice changes the world, add its visible trace there (or to `aftermath()` / `coveScene()`), not as a one-off tween.
- **No character animation.** Poses switch; they never tween. Only the world moves: sea, rain, beam, lightning, flame and stove fire flicker, the ship light, the rope and gaff (objects).
- **Key words:** people and things that matter print in the key colour (`CFG.key`, amber by default, darker mix on paper). Automatic for `KEYW`, first mention per line, max 3 per line. Force any phrase with `{braces}` in a line. Add new important nouns to `KEYW` (keep it short; it is "what is being talked about", not emphasis).
- **Player portraits:** friends' photos only, slot `p_<id>__photo`, uploaded in the Art Desk.
- Text over the scene uses solid ink labels (`body.tb-box`) so it never sinks into the dither.

## Design decisions (from the user — keep them)

**Look**
- Grayscale lighting dithered to exactly **two colours**, in a Papers Please spirit. "Not more, but better."
- Medium or Large pixels only. Keep the Art Desk minimal; advanced options stay under "Fine-tune".
- **People (Nov 2026 rework):** the photo faces were dropped (heads looked pasted onto bodies, too much tech). Now cut-paper silhouettes, no faces, no animation; scenes get the fine-tuning instead of movement. Red is a subtle tint for **anger only**. The old version is in `archive/`.
- No hands or quills; the logbook is a plain readable page.
- What you see must match what you read, and **every action leaves a visible trace**: going outside cuts to the cove, sleepers' heads drop, people who leave vanish from the chair (door open, rope), the dead lie on the floor, the burned stove glows, the clock shows the hour, the oil gauge is always visible.
- Mentioned people and things are coloured in the text (key colour).

**Tone and rules**
- Brutal and grotesque from the start, but no self-harm instrument as a usable "solution". Violence against others in the fiction is fine.
- One life per player. Friends: Szymon, Michał, Bartek, Madzia, Wojtek, plus "Someone else". Telemetry is disclosed on the roster screen.
- The ending shows only rare and stand-out things; the full detail is folded away.

**Story (5 nights)** — see `story-plan.json` (also editable in the story map)
- One keeper, slowly breaking. Nights unlock instantly (for now).
- **The twist:** the player is *literally the monster*, the one choosing at a screen. Each night ends with the keeper talking to it. At night 5 the monster is physically real whatever you said; what you said decides whether he turns the dark inward or outward.
- The way out is earned: make him face the truth, then let him go on purpose at the end. Freezing at the end lets the monster take him.
- **Shared world:** the sea returns other players' losses, their logbooks become yours, and majority choices shape the world.

**Night 1**
- Opening: a minimal centred intro, then pick 3 of 6 items.
  - Hidden greed: click a fourth item three times to force it, up to 6. The rope gets less time and the keeper comments.
- The rope: save the boy (Ellis) or the old man (Crane). Each item has concrete uses:
  - Gaff: hook the second person too, so **both** live. Then Crane stabs Ellis, and you side with Crane (he later steals a tin) or kill Crane (pistol, knife or gaff).
  - Knife: cut the box from Crane, or cut a tin off a drowned sailor.
  - Finger: Crane knew her. At dawn you can give the ring to the sea.
  - Pistol: take the box at gunpoint, force Ellis out at gunpoint, use it in the fight, or fire a flare at dawn.
  - Fat: burns in the stove without using oil.
  - Laudanum: drug the survivor.
- 1:30 stove (lamp oil is the only fuel). 2:30 clue. 3:12 the flame gutters; it's a different scene if you already have enough oil.
- 4:30 the live Claude scene (dominance or truth, which changes trust visibly). Dawn: the ship is the **MARGARET**, which sank here 20 years ago.
- The keeper's accusation (face close-up), then the logbook.

**Night 2 (old draft, superseded by beat-sheet.md)**
- The drowned person most players let die washes up. Rob them or bury them.
- Sleep (trust decides whether the lamp is kept) or stay awake.
- 3:12: another player's real logbook. Read it or burn it for oil.
- 6:30 the relief boat: bring it in or turn the beam away.
- "What are you?" Nobody, or The one who decides. **Carry this answer into Night 3.**

**Nights 1–5** follow `beat-sheet.md`; `plot-plan.md` holds the decisions behind it. Ellis, Crane and Moss are plain people with no tie to the MARGARET; trust shapes them. The live Claude scene was cut (`genLive`/`FALLBACK` are unused; the `sample` capability can be dropped at the next publish). **Moss (decided by the user):** keep him as written: a Board assessor with "by any means" orders, his father died on the MARGARET, and trust decides whether he helps or turns on the keeper. Other open questions are in `story-plan.json` notes.

## Tests (Playwright, headless)

```bash
pip install -r requirements.txt && playwright install chromium   # or set CHROME=/path/to/chrome
python tests/paths.py LLRLLLLLL tag gaff,pistol,finger [LRLLL/LLLLR/LRRR/R]  # all nights: L/R/T per choice, nights 2-5 joined by /; prints prompts, keeper lines, ending
python tests/syntax.py                                            # compiles the script (no Node needed)
HIDE_TITLE=1 python tests/make_dbg.py && python tests/looks.py Ledger,Papers   # renders scenes per look
HIDE_TITLE=1 python tests/make_dbg.py && python tests/scenes.py [room_fight,...] # every tableau from a run state (MOBILE=1 adds 390x844)
python tests/storymap.py                                                       # story map loads, edits, patches cleanly
python tests/make_dbg.py && python tests/board.py                              # board with fake friends
python tests/perf.py                                                           # fps at 1080p (expect ~60)
```

Screenshots go to `tests/out/`. On Windows without Playwright's own Chromium, point `CHROME` at Edge: `C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe`. To check syntax after an edit:

```bash
node -e "const s=require('fs').readFileSync('index.html','utf8');new Function(s.match(/<script>([\s\S]*)<\/script>/)[1]);console.log('ok')"
```

## Archive

`archive/` holds what the silhouette rework replaced: `index-v1-photo-faces.html` (the last photo-face build), the StyleGAN faces pipeline (`archive/tools/faces`) and its test. Nothing in the game uses them.

## Known loose ends

- Story-map checks flag pre-existing gaps: `clue` and the Night 2 keys have no `LBL` entry; `S.f.burnt`, `S.f.douse`, `S.f.margaret` are set but never read; `S.f.boycoat` is read but never set (so the "give him the boy's coat" option can never appear).
- `V.boxShift`, `V.photoFlip`, `V.cupSlide` are leftovers in `V`/`syncVisual` and do nothing now.
- The `drawItem` code for removed items is gone, but check `ITEMS`/`IBOX` stay in sync when items change.
- Mobile: check that the logbook page and the choice cards don't overlap on narrow screens.
- Nights 3–5 are a first draft: tune `BRUTAL` and oil (`startNight`) after playtests.
