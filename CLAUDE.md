# The Keeper — project brief for Claude Code

A moral-choice horror game about a lighthouse keeper, played with left/right drag choices. Everything ships as **one self-contained file: `index.html`** (HTML + CSS + JS, about 300 KB). No build step.

**Source of truth for the story:** `beat-sheet.md` (night by night, in words) and `tools/spine.html` (the same, as a visual map). Change them together with the game.

**Story spine (dev only, never ship):** `tools/spine.html` is the high-level map of the plot: five nights × five threads (Ellis & Crane, Moss, the lamp & oil, the wife, real-or-in-his-head), every major decision with what it causes, dashed links for what comes back later, the endings map, and a "Loose ends" list. Data lives in `NIGHTS`/`LANES`/`SPINE`/`ENDINGS`/`LOOSE` at the top of its script: **update it whenever the story spine changes.** The user marks cards keep / change / cut / unclear and writes notes there; "My notes" gives a markdown list to paste into the chat. Treat those notes as design input.

`archive/` holds planning history only (the first decisions, the old 7-night plan and the old line-by-line story editor). Nothing in the game uses it.

## Where it runs

- **Live:** a claude.ai artifact. Title "The Keeper", slug `556b2456-0170-485e-b4f6-e28e8d869a78`, https://claude.ai/artifact/BYmwpg4zQxVnZP2iNcjdDH (private to the owner until shared).
- **Online for friends, no sign-in (the main way to play now):** GitHub Pages serves the `gh-pages` branch, which holds only `index.html` (`tools/deploy-pages.sh` refreshes it; run it after every tested change to main). Shared runs live in a free Firebase Realtime Database: `const SHARED_DB` in `index.html` (empty until the user creates it; then each player sees only their own run). Setup steps for the user: `SETUP.md`. The user does not want players to sign in to anything.
- **Invite links (open mode):** a player opens `<site>#<id>-<key>`; the link is their identity, one run per link under `keepers/<id>`, resumable on any device. `INVITES` (main: Misiu, Szymon, Jacek, Bartek, Madzia and Wojtek, the owner's own player link; extras Dawid, Jurek, Tate; more in the db under `invites/<id>`) store only `h53` hashes of the links. The owner link `#owner-<pass>` (hash `OWNER_H`) derives every key (`keyFor`), turns on the Art Desk and its **Invite links** panel (copy, clear a run, add a keeper) and the **Owner summary** (`showAdmin`, `#admin`): counts, every player's state, last seen, time played, Copy link / Copy message (`shareMsg`) / Clear run, add a keeper (`addKeeper`), the owner's test run, links to the site, repo, SETUP, Pages settings and the Firebase console, and things to know. Owner-only: the title shows its button only with `OWNERPASS`. A browser that started one watch keeps it (`localStorage 'keeper-me'`). No link = `gated()`: "By invitation only" plus the board. The owner's own run is `keepers/owner`, a test run never shown. The owner link and player links are in `owner-links.local.md` (git-ignored, never commit or print it in shared places). `file://` (`DEV`) skips the gate and the db, so tests and local play keep the roster picker.
- **Locally:** just open `index.html`. Without the claude.ai runtime it falls back to `localStorage`, and the board only shows your own run.
- **Code:** GitHub `Kakalud/the-keeper`, branch `main`.
- **Runtime APIs** (inside claude.ai only), reached through `window.claude.use(...)`:
  - `db`: documents `keepers/<uid>` (one run per user), `config/art` (look settings) and `artimg/<slot>` (uploaded portraits)
  - `user`: profile names
- **Declared capabilities** (must stay in sync if you add storage paths):
  - db rules:
    - `keepers`: read view, write owner
    - `keepers/{self}`: write interact
    - `config`: read view, write owner
    - `artimg`: read view, write owner
  - `user` with scope `profile`
- **Publishing a new version:** from Claude Code, the `Artifact` tool can publish `index.html` with `url` set to the link above (read the live version first; a refused publish hands back the diff, which counts as the read). Or use the claude-artifacts MCP tools if this Claude Code session has them: `get_artifact`, then `publish_files` with the slug, `base_version` = current version and mode `patch`. Otherwise, open a claude.ai chat and ask Claude to publish `index.html` to that slug. Never publish `dbg.html`.

## Map of index.html (search for these section comments)

| Section | What lives there |
|---|---|
| `/* VOICE ...` | Writing rules: terse, cold, second person, until the keeper turns around |
| `state` | `fresh()` defines `S`, the run state. `V` is per-frame visual state |
| `audio` | WebAudio `snd.*` (thud, tick, sting, thunder, drone, rope, splash...) |
| `drawing: lit in grayscale...` | Scenes: `sky`, `seaBase`, `tower`, `rocks` (+ `wreck`, `fishBoat`), `coveScene`, `inside`, `face`, `book`, `rosterScene` |
| `people: cut-paper silhouettes` | `FIG` (each person's poses as primitive lists), `KEYES` (the keeper's eyes per moment), `sil()` (draws primitives + rim light), `figure(who,pose,x,y,s,opts)`, `PALE`, `seaPerson`, `aftermath` (wreck wood, bell, the replacement keeper), `roomState()` + `stove`/`door`/`coatHook`/`stairs`/`photo` |
| `two colours` | `thresholds()` (pattern/coarse/halftone/lines/hatch/grain/none), `dither()` (levels, gamma, clarity, tone steps, outlines), `duo()` (palette + red) |
| `text + choice UI` | `KEYW`/`keySegs`/`keyHTML` (key-word colouring), `typeOut`, `say`, `sayBig`, `choose({prompt,left,right,timer,hint,ask})`, `cut(scene)`, `hourChip`, `mark`, `later`, `whisper` |
| `the Art Desk` | Owner-only side panel: `LOOKS`, `PRESETS`, `CFG`/`DEF_CFG` (incl. `key` colour), scene preview (`DESK_VIEWS`), player-portrait uploads (`processImg`) |
| `outside Claude` | Open mode: `SHARED_DB`, `rtdb()` (Firebase over fetch, shaped like the Claude db; each doc stored as one JSON string `j`), `h53`, `INVITES`, `OWNER_H`, `readOwner`, `inviteFor`, `loadInvites`, `initOpen`, `gated()` |
| `store` | `initStore` (Claude runtime, else `initOpen`), `saveState` (with telemetry), `loadKeepers` (skips `owner`), `count()` for shared stats |
| `what he keeps close` | `ITEMS` and `KIT` (boat hook, knife, her finger: everyone carries all three), `drawItem`, `itemIcon` |
| `who keeps watch` | Roster (from `INVITES`, `syncRoster`), `welcome()` for an invited player, telemetry `TEL`/`telLine`/`telChoice`/`TEL_KEYS`, the board `showBoard` (how it ended, trophies, each keeper's card, the big choices), `TROPHIES`/`trophiesHTML`/`kstatsHTML` (`TROPHY_AT`=5), `MEAN`/`spectra` (the folded "You among the other keepers" scales). `buildInvites()` (the owner's panel) sits next to `openDesk` |
| `Night 1` | `play()`: the whole first night |
| tracks | `belief()`/`BELIEF` (in his head − / real +, BIG choices only), `stance()`/`TALK_KEYS` (truth / comfort / silent), `brut()`/`BRUTAL`, `S.refuse` (timeouts), `back()` (the "This came back" ledger), `talk()` (every night's talk) |
| `Night 2` | `play2()`: the survivor holds the light (the body, collapse, the spilled oil, two boats) |
| `Night 3` / `Night 4` / `Night 5` | `play3()` (Moss holds the light), `play4()` (the monster holds it: `burnHour`), `play5()` (the cup, `climbSteps()`, the gallery) + `ENDINGS`, `epiFor`/`acts`, `endingFor()`, `FACING`/`facing()`/`ladderOf()`, `goFree()`, `goTaken()`. Helpers: `dawnOil`, `endNight`, `talkOpen`, `recap`, `WPN`, `mossAlly` |
| five nights | `NIGHTS`, `NIGHT_KEYS`, `PLAY`, `startNight(n)`, `doneN()`; `S.night` = night being played, `S.nd` = last finished |
| `his hand` / `end: the dawn ledger` | `slip()`/`slipLvl()`, `handHint(n)`, `logbookHTML` (his logbook in a hand that shows how he is doing). `showEnd()`: nights 1–4 show the dawn page; after night 5 `finalHTML()` builds **the Board's file on the keeper**: hero (ending shot with a survival stamp), I the verdict (the ladder drawn as a lighthouse, plus belief / cruelty tallies / truth faced), II the five nights as a timeline (`lossesOf`, `oilPips`, glyphs `FG`), III his last logbook entry, IV what came back as a chain, V what could have been (map of the eight endings: `END_GLYPH`/`END_WHERE`/`END_HOW`, CSS `.emap`), then folded extras. A new ending needs entries in all three tables and a grid area. **Wording rule:** say "the monster is real" / "the monster is in his head", never inside/outside. |

### Conventions

- **Choices** are stored as `S.c[key] = value`, and they make a run resumable: every block is guarded by `if(S.c.key===undefined)`. Call `saveState()` after each one.
- `S.f` holds story flags (`both`, `sided`, `craneKilled`, `ringsea`, `relief`, `held`...). `S.trust.{ellis,crane,moss}` tracks trust. `S.oil` is in tins, and 6 are needed for a night. `S.survivor` is `'ellis'|'crane'|null`.
- `chain('...')` adds a cause-and-effect line for the dawn page: `S.chain` for night 1, `S.chain<n>` after.
- **Each night someone else holds the light** (you, the survivor, Moss, the monster, the keeper alone): small choices, one BIG belief choice, the talk. The lamp weakens: 5, 4, Moss's hidden ration, 0 (burn things), 2.
- **The player's goal is a ladder,** not a pact: keep him **alive**, if you can **sane** (`brut() < BRUTAL`), if you can **aware** (`facing() >= READY` = 5: the four `FACING` moments (logbook truth, guessing the oil right, asking Moss, going down to his wife) plus every *truth* answer in the talks). `ladderOf(run)` is used by the final page and the board. "Real or in his head" has no objective answer.
- **Feedback is diegetic, never a bar, and choices never advertise what they score.** His logbook's hand on every dawn page is the only meter in play, plus `handHint(n)`: one line in his own words, only when a rung is at risk (alive, nights 3–4, from what the climb will lack; sane, at cruelty 5–7; aware, nights 3–4 while still reachable). It replaces the calm "ready for tomorrow" line; never the words alive/sane/aware or numbers. **After a choice, one strip:** `later(text)` puts the note first and `cqShow` adds only world facts (+/− oil, the ship came closer, someone is gone). `mark()` is only for the big reveals. Other keepers' numbers pop up (`showStat`) only at the BIG choices and the ending.
- **The talk:** every night ends with it, via `talk()`: he asks about tonight, you answer once, he replies. Left = **truth** (it hurts; counts toward *aware*), right = **comfort** (calms his hand: `slip()` −.4 each). The option texts only say what you would tell him, never what it scores, timer = **silent** (his reaction grows: "Quiet is not the same as letting go."). Keys `why`, `n2why`, `n3talk`, `n4talk`, `n5cup`. He first quotes a choice you made very fast (<1.5s) or very slow (>10s) (`timingLine`) and, after you answer, says how many other keepers answered the same. One close-up per night (`talkOpen`): his eyes do not react to each answer. The talks do **not** move belief.
- **BIG choices move belief** (`BELIEF`), and only they do: `log` (truth −/lie +), `n2oil` (me −/him, thing +), `n3report` (sign −/refuse +), `n4wife` (guilt −/warn +). So belief is −4…+4; 0 = he never decided (Over the Rail).
- **Each night starts with `previously()`**: who is on the rock, who is gone and why, in plain words, plus the survivor's grief (`griefLine(n)`). Hidden truths are revealed with a `mark` ("You were right/wrong about the oil").
- **Ellis and Crane:** Crane is Ellis's uncle; Crane's son was the first to go under in the wreck (drawn snapped in half: `wreck()`). That grief is why Crane stabs Ellis. You walk in on it (`FIG.crane.kneel`, `V.kneelHold`): *Look away* (`fight=side`) or *Stop Crane* (`kill`). The gaff is **the boat hook** in player text (the key stays `gaff`); the rope is torn away after the first rescue (`V.ropeGone`). Hooking the second man costs the hook: the sea takes it (`S.f.hookLost`; `hasI('gaff')` is then false), so it cannot help on the night 5 stairs.
- **Night 2's drowned body** is the one *you* let drown (Crane with his box, Ellis, or Crane's son after a double rescue), plus a line on how many other keepers let him drown too.
- **Moss is "your replacement"** in player-facing text (never "relief"): a Board assessor with "by any means" orders; trust decides whether he helps or turns on the keeper. If you save the fishing boat, he comes in daylight on day 3 (said at both points).
- **Who is asking:** every choice shows a speaker line above its prompt (`choose({...,ask})`). Default "You decide for the keeper"; talks use "The keeper asks you"; people use "Moss asks the keeper" etc. Prompts say plainly what the choice is about; option subs say what happens. A card can show an item icon (`icon:'gaff'|'knife'`).
- **The gallery (night 5):** the keeper asks "Are you still with me?" (not if he became the butcher): *Let him go* works only when aware (otherwise the card says "He is not ready. He has looked away too often.", no number); *Stay with him* gives the belief ending; the timer gives **It Takes Him** (`goTaken`).
- **Endings** (`endingFor`, on `belief()`): |belief| ≤ 1 = fight (Over the Rail); `brut()>=BRUTAL` → real: butcher, in his head: puppet; else real: sane, in his head: devoured. Earned *Let him go* = free; freezing = taken; two climb fails = stairs. Epilogues name your acts (`epiFor`).
- **Endings are shown:** scene `gallery` (`endScene`) draws still shots per beat via `V.endShot` (confront, strike, strike2, fallen, burn, ash, leash, grab, eaten, empty, rail, hold, fall1, fall2, fell, sink, stairs, stairsAfter). Brutal endings show the kill in several shots; the monster stays a silhouette. Whoever survives speaks last (`face` or `mface`; `ENDING_SURVIVOR`).
- **His hand:** `slip()` = cruelty×.35 + belief beyond ±1 ×.6 + climb wounds×.6 → `slipLvl()` 0 steady · 1 uneasy · 2 slipping · 3 breaking. Steady: neat lines, a tower sketch, what he readied for night 5 (`HAND_PREP`). Slipping/breaking: tilting, repeated and crossed-out words, margin drawings, ink blots. Aware: he writes to you (`HAND_AWARE`). Night 1's entry is the logbook you chose.
- **Payoffs:** call `back('...')` when an earlier choice comes back; the dawn page lists them under "This came back". Wording: plain cause and effect, "Because you … on night N, …" (or "The truth about night 2: … You guessed right."). Climb steps record help (`pay`) and misses ("It caught him: …"). Hidden truth: `S.f.oilTruth` (night 2, revealed night 4).
- **The climb** (`climbSteps`): 4 timed steps; left = careful (passes only if what was planted is there), right = desperate (costs a wound), timer = fail. Two fails = `stairs`.
- **Consequence chips:** `cqShow` diffs a snapshot (`cqSnap`) and shows only world facts (oil, the ship coming closer, someone gone). No trust, cruelty, belief or silence chips. State changes must happen right after the choice (before the first `await`) to show up.
- **Keeper whispers:** one per night at the big choice, and one on the gallery.
- **The dawn page:** his logbook and "This came back" lead; the night in three lines, rare choices and the full list are folded under "Tonight, in full". Night 1 also shows what he kept and other keepers' logbooks.
- **The board** (`showBoard`) opens only after the player finishes night 5 (`seesBoard()`; the owner and local play always see it), so nobody is spoiled: how it ended, then the **trophies**, then one card per keeper (ending, the ladder ✓/✗, their numbers, the rarest thing they did, what they did at the rope), then who chose what at the big choices (`BIG_CHOICES`, `choiceSplits`). No tabs. Only the main five show as "not yet". **Trophies** (for fun, from the user's list) open once `TROPHY_AT` (5) keepers have finished all five nights and stay there: Fastest Fingers (clicks+keys per active minute), The Long Stare / Quickest Thinker (average choice time), Didn't Read a Word (lowest share of lines read), Brutal Tyrant (`brut`), Softest Heart (`meaning().m`), Monster Hater (belief real + fights on the climb + a killing ending), Bravest (`facing`), Least Decisive (timer ran out). Ties share; if everyone ties nobody gets it. Each keeper's numbers (`kstatsHTML`: time at the watch, seconds a choice, fastest, % read, timer, cruelty, truth) also wait for the unlock. Active time = time reading lines + time choosing, so breaks between nights do not count.
- **Plain text rule:** short sentences, say what happens, names over pronouns when unclear, no riddles.
- **The wife** gets one trace per night: N1 her photograph, N2 the dream, N3 the Board's file (lost on the MARGARET within sight of this light), N4 on the rocks.
- **The lamp is upstairs.** Scene `lamp` (`lampRoom`) shows the lens and the tank (one mark per tin, the dawn line at 6). `pour(n)` tips tins in; `gain`/`spend` flash a note under the HUD. In the room, the lamp is the light falling down the stairwell; the table light is just a lantern. **Burning is fire, never oil:** `burnHour(n,line,fuel)` with `FUEL` draws a fire in a pan under the lens ("BURNING: THE CHAIR"), the tank reads dry and the HUD says there is no oil.
- **Amber in the picture:** whatever the line on screen mentions (`HOTK` maps key words to objects) is printed in the key colour in the scene: `hotDraw(key, fn)` with the same geometry, `paintHot` after dithering. New objects should call `hotDraw`.
- **Name tags:** every person on screen carries a tag (`figure(...,{tag})` / `tag()`), synced to `#tags`. Moss stands behind the table; survivors sit; the dead lie on the floor.
- **Shared stats:** each new choice key needs entries in `PHR` (a phrase like "burned her photograph") and `LBL`, only for values the game can produce. Add the key to `TEL_KEYS` if it's a real choice, so timings line up.
- **People are silhouettes, not portraits.** One ink shape per person. Who: the outline (Ellis thin with a flat cap; Crane broad with beard and sou'wester; Moss with a peaked Board cap, greatcoat and satchel; the drowned bareheaded, `sailor.stand`). What happened: the pose (`sit`, `sleep`, `lie`, `sea`, `under`, `kneel`, `stand`, `huddle`) plus props. Every full body has legs and boots. Seated figures at the table show their legs under it (the table is open): `FIG.<who>.legs(d)` via `SEAT()`, passed as `figure(...,{legs})`, and the chair has a seat and legs below the tabletop. Crane is the broadest, but only by a little (about 1.25× Ellis), not a mound. **Eyes:** the light primitive `['D',cx,cy,r]` draws 1–2 crisp pixels (light on ink figures, dark on `PALE` ones), only for the living who look; none on sleepers or the dead. Helpers: `ROT`, `CAP_E`, `CAP_M`, `HAT_C`, `EYES`, `HAND`, `EARS`, `LIE`; `FIG.<who>.coat(pose)` takes the pose. Against the lit wall figures are ink with a rim of light; against the dark they are `PALE`. The keeper's close-up is a backlit bust; his mood is only his eyes (`KEYES`).
- **The picture follows the state.** `roomState()` derives the room from `S` (who sits, who kneels, who lies on the floor, who is upstairs, stove lit or cold, coat, door open + rope, box his/yours/open/fingers, key, logbook, torn stair, wet prints, the spill, the monster in the doorway `beastIn`), so resumed runs look right. **Someone at the lamp** (`V.upstairs`): the chair is empty and the top of the stairs is tagged ("ELLIS IS UP AT THE LAMP"); once the chair is burned, the survivor sits on the floor. When a new choice changes the world, add its visible trace there (or to `aftermath()` / `coveScene()`), not as a one-off tween.
- **No character animation.** Poses switch; they never tween. Only the world moves: sea, rain, beam, lightning, flame and stove fire flicker, the ship light, the rope and the boat hook (objects).
- **Key words:** people and things that matter print in the key colour (`CFG.key`, amber by default). Automatic for `KEYW` (longest match first, so "boat hook" never lights the boat), first mention per line, max 3 per line. Force any phrase with `{braces}`. Keep `KEYW` short: it is "what is being talked about", not emphasis.
- **Player portraits:** friends' photos only, slot `p_<id>__photo`, uploaded in the Art Desk.
- Text over the scene uses solid ink labels (`body.tb-box`) so it never sinks into the dither.

## Design decisions (from the user — keep them)

**Look**
- Grayscale lighting dithered to exactly **two colours**, in a Papers Please spirit. "Not more, but better."
- Medium or Large pixels only. Keep the Art Desk minimal; advanced options stay under "Fine-tune".
- **People:** cut-paper silhouettes, no faces, no animation (the photo faces were dropped in Nov 2026: heads looked pasted on). Red is a subtle tint for **anger only**.
- No hands or quills; the logbook is a plain readable page, written in his hand.
- What you see must match what you read, and **every action leaves a visible trace**: going outside cuts to the cove, sleepers' heads drop, people who leave vanish from the chair (door open, rope), the dead lie on the floor, the burned stove glows, the clock shows the hour, the oil gauge is always visible.
- Mentioned people and things are coloured in the text (key colour).

**Tone and rules**
- Brutal and grotesque from the start, but no self-harm instrument as a usable "solution". Violence against others in the fiction is fine.
- **One playthrough per player.** The other endings are revealed in "What could have been". Friends: Misiu, Szymon, Jacek, Bartek, Madzia, plus Wojtek (the owner, who also plays with his own link); extras Dawid, Jurek, Tate, and more the owner adds. Telemetry is disclosed on the welcome screen.
- **Free to open, no sign-in for players.** Each player gets a personal link, plays once, cannot take another player's link from the same browser, and can revisit the board.
- The ending shows only rare and stand-out things; the full detail is folded away.

**Story (5 nights)**: see `beat-sheet.md` and `tools/spine.html`.
- One keeper, slowly breaking. Nights unlock instantly (for now).
- **The twist:** the player is the voice choosing for him, *literally the monster* at the screen. Each night ends with the keeper talking to it. Whether the monster is real or in his head stays ambiguous on purpose.
- **The goal is a ladder:** alive, then sane, then aware. The best ending is earned: make him face the truth, then let him go on purpose at the end. Freezing at the end lets the monster take him.
- **Every keeper starts the same:** the boat hook, the flensing knife, her finger (no item picker).
- **Shared world:** other keepers' choices show up as short notes ("7 of 10 keepers let him drown too"), their logbooks appear on the dawn page, and the drowned crowd grows with how many keepers let people drown. No group goal.
- Ellis, Crane and Moss have no tie to the MARGARET; trust shapes them. Crane and Ellis are uncle and nephew.

## Tests (Playwright, headless)

```bash
pip install -r requirements.txt && playwright install chromium   # or set CHROME=/path/to/chrome
python tests/paths.py LLRLLLLLL tag [kit] [LRLLL/LLLLR/LRRR/R]   # all nights: L/R/T per choice, nights 2-5 joined by /; prints prompts, keeper lines, ending (the kit argument is ignored now)
python tests/syntax.py                                            # compiles the script (no Node needed)
HIDE_TITLE=1 python tests/make_dbg.py && python tests/looks.py Ledger,Papers   # renders scenes per look
HIDE_TITLE=1 python tests/make_dbg.py && python tests/scenes.py [room_fight,...] # every tableau from a run state (MOBILE=1 adds 390x844)
python tests/make_dbg.py && python tests/board.py                              # board with fake friends
HIDE_TITLE=1 python tests/make_dbg.py && python tests/final.py [free,butcher,...]   # final page per ending, desktop + 390px (FAKE=1 adds friends, NOIMG=1 drops the shot)
python tests/perf.py                                                           # fps at 1080p (expect ~60)
OWNER_PASS=... python tests/admin.py                                           # the owner summary: seeded players, copy buttons, add a keeper, phone layout
OWNER_PASS=... python tests/invites.py                                         # open mode over http against tests/fakedb.py (a stand-in Firebase): gate, owner panel, one invited run, the lock, trophies
python tests/fakedb.py 8765                                                    # serve index.html + a fake db by hand: http://localhost:8765/index.html
bash tools/deploy-pages.sh                                                     # put index.html on the gh-pages branch (the live site)
```

Screenshots go to `tests/out/`. On Windows without Playwright's own Chromium, point `CHROME` at Edge: `C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe`. `dbg.html` exposes `window.__d` (state, `setS`, `showEnd`, `slip`...) for rendering any state.

## Known loose ends

- `S.f.burnt`, `S.f.douse`, `S.f.margaret`, `sides`, `wifeWords`, `oilRight`, `dark4a`/`b`/`c`, `mossLamp` are set but never read. *Give it your hand* (night 4, hour 3) only shows if nobody is left to send, which cannot happen yet.
- Oil is a budget for the whole night, not a tank that drains: the HUD and the lights-out hour (`1+tins`, never earlier than the last beat shown) follow that. Night 2 only goes dark if the tank hits 0, and night 5's 2 tins always light the rocks.
- On night 5 Moss is drawn standing while the text says the others sleep; night 4's wife knocking "from inside the room" is not drawn.
- Mobile: check that the logbook page and the choice cards don't overlap on narrow screens.
- Nights 3–5 are a first draft: tune `BRUTAL` and oil (`startNight`) after playtests.
- The open mode's db rules trust whoever has the page (no accounts): fine among friends, not tamper-proof.
