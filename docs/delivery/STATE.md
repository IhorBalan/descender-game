# Delivery state

The shared state of the delivery pipeline. Project memory is off for this
project, so the coordinator and the threads keep it here. The coordinator
owns `roadmap`, `backlog`, `decisions` and `playtest`; threads report
changes to it rather than editing those sections directly. A thread that
changes how work is verified updates `verification` in its own pull request.

Task statuses: `proposed`, `approved`, `rejected`, `in progress`,
`in review`, `merging`, `done`, `parked`, `needs local`, `waiting on me`.

## Roadmap

Revision 2, 2026-11-10: Ihor set a new direction. The story is parked
(`docs/story/PARKED.md` points to every part of it), art is not the focus,
and the game is built mechanics first: the tools that make a mechanic easy
to build and try, then movement, then combat, then enemies. Everything
stands in simple shapes until the mechanics are right. Revision 1 (the
region-by-region roadmap drafted 2026-11-06, in the project files as
`planning/roadmap.md`) is kept below under "Parked".

**Current milestone: G1, the mechanics lab and its tools.**

Principles: mechanics before content; one mechanic at a time, each with a
place to try it and a test that measures it; simple shapes, no art; small
milestones, each playable; the rebuilt Paradise and the prototype world stay
playable as they are.

### G0. The story is parked (done with T-0012)

The story elements leave the game behind one switch
(`Story.StoryMode.Parked`): story triggers, talking NPCs and relics do not
spawn; the script, the dialogue file, the code and the placements stay.
Done when: a run of Paradise plays no dialogue, the dialogue tests still
pass with the switch off, and `docs/story/PARKED.md` says how to bring it
back.

### G1. The mechanics lab and its tools (done 2026-11-10, T-0012 to T-0017; Ihor's playtest is open)

A place and a toolkit for building mechanics fast, all in simple shapes.

- **The lab**: a scene made from data in code (no art, no hand-placed
  objects), with a station for each mechanic, reachable from the title
  screen's developer entry and the dev console; a new station is a few lines
  of data.
- **Placeholder shapes**: one component that draws a labelled square,
  circle, diamond or triangle in a colour, used for every item, trigger,
  platform and enemy until art exists.
- **Triggers**: one trigger component with a condition (enter, leave,
  interact, hit; once or every time; needs an ability, an item or a flag)
  and a list of actions (grant an ability, give an item, set a flag, open a
  door, start a platform, show a message, move the camera, spawn something),
  so an item or a switch is data, not a new script.
- **Camera zones**: areas that set where the camera sits (offset, zoom,
  locked axes, look-ahead), blended on entry.
- **Live tuning**: every number in `PlayerTuning` and every ability can be
  changed while playing (dev console and an overlay), and a changed value
  can be written back to the asset.
- **Measured mechanics**: PlayMode tests that drive the hero through the
  `IHeroInput` seam in the lab and measure each move against its tuning
  (jump height, double-jump height, dash length, coyote time, input buffer).
- Done when: Ihor can open the lab, try every existing move at its station,
  change a number and feel the difference, and place a new item with a
  trigger without writing code.

### G2. Movement (done 2026-11-10, to be signed off by play)

Every move finished against its lab station, then the world pieces that
movement needs. The hero's moves: run, jump (variable height, coyote time,
buffer, corner correction), double jump (Wings), dash and light dash, wall
grip and wall jump, glide, drop through a ledge, slam. The world's pieces:
moving platforms the hero rides, one-way ledges, bounce pods, crumbling and
timed platforms, wind and lift zones (the zone 6 steam vents and the zone 7
wind), switches and doors, hazards with a return to safe ground, and
whatever the audit in G1 shows is missing (candidates: ladders or climbable
vines, water, ledge grab). Done when: each move and piece has a station, a
measuring test and tuning Ihor has signed off by play.

Planned as T-0018 to T-0024 (2026-11-10). G1 showed three gaps they start
from: nothing reads `PlayerTuning.cornerCorrection`, riding a moving platform
was never tuned or tested, and the hero's input has no "up".

### G3. Combat (done 2026-11-12, to be signed off by play)

The sword (reach, timing, hit-stop, knockback, the air and down attacks),
the cast (Holy Light), the slam (Smite), healing, damage and invulnerability
rules, breakable things, and a training dummy and damage read-out in the
lab. Done when: each attack has a station and a test, and a fight against
dummies feels right to Ihor.

Planned as T-0026 to T-0031 (2026-11-10). What the code had at the start:
one forward swing, the same on the ground and in the air; no up or down
cut and no combo; the enemy decides its own knockback, so attacks cannot
differ in push; one hit-stop for every hit; no dummy, no damage shown,
nothing that breaks; and of combat only the slam's speed under a test. The
dummy comes first, because every later task is tuned against it.

### G4. Enemies (done 2026-11-14)

Enemy archetypes in simple shapes, built from behaviours that can be
combined (patrol, chase, ambush, shoot, dive, shielded, summon), spawners
and encounter rooms (doors that lock until the room is clear), telegraphs
before every attack, and one boss pattern as the template for the rest. Done
when: an arena in the lab runs each archetype and a mixed encounter, with
the enemy data tests covering them.

Planned as T-0032 to T-0037 (2026-11-12). The ported enemies (`Walker`,
`Flyer`, `Hanger`, `Boss`) each hold their habits inside one class and
ignore what a strike is and how it pushes. The plan builds a new enemy,
`Foe`, from a body and a list of small behaviours, in shapes, in the lab,
and leaves the ported ones alone until the art comes back; they can then
be re-made from the same parts one at a time.

All six tasks are merged (2026-11-12, #197 to #202). What is left of the
milestone is Ihor's playtest of the lab rooms `foes`, `chase`, `air`,
`guard`, `arena` and `boss`. T-0038 (#203, merged 2026-11-14) adds one run
through everything, the `gauntlet`, so the mechanics can be felt together.

### G5. The old enemies, re-made (done 2026-11-14)

Ihor's choice on 2026-11-14, after the gauntlet. The ported enemies
(`Walker`, `Flyer`, `Hanger`, `Boss`) are re-made from `Foe` and its
behaviours one at a time, so the regions play by the lab's rules: a strike
with its push, a telegraph before every attack, armour, encounters. Shapes
stand in for the art, as in the lab. Done when: no region placement spawns
one of the four old classes, and they are deleted.

- T-0039: the walker's habits that `Foe` lacks, as parts: `Pounce` (long
  and high, or as a lunge short and low), `Retreat` and `Shoot.nearest`
  (the hurl), `Quake` (the old slam's wave). Lab room `habits`.
- T-0040: a foe in the world: `FoeWorld` registers a kind by its character
  id and the placements of that character make a foe from its recipe; a
  kill is remembered in `Kills`, and the foe leaves what a `WalkerProfile`
  leaves (`FoeDrops`). No kind is registered yet, so the regions do not
  change.
- T-0041: the walker placements make foes: `FoeKinds.FromWalker` turns a
  `WalkerProfile` and the placement's habit into a recipe, and `FoeWorld`
  uses it wherever the catalog's prefab is a `Walker`
  (`FoeWorld.Remakes` turns that off). They stand as shapes in the
  profile's dust colour. `Walker` itself stays until T-0043: the old boss
  still calls imps from its prefab.
- T-0042: `Flyer` and `Hanger` the same way: `Haunt` (a flier comes at a
  hero in its sight, or hangs over him), `Dive.damage` (a drop that takes
  its own hearts), `FoeKinds.FromFlyer` and `FromHanger`. The three old
  classes stay until the boss goes, like `Walker`.
- T-0043: the bosses as foes: `FoeKinds.FromBoss` turns a `BossProfile`
  into an armoured foe that sleeps (`Ambush`) until the hero is within half
  its old arena, then fights a `Pattern`: a swing, its body's move (a
  brute's wave, an angel's bolt, an imp king's imps) and a charge; quicker
  from half its health, and with a third phase at a quarter for the bosses
  that had a third move. It leaves its motes, loot and the flag that keeps
  it dead (`FoeDrops.motes`, `FoeDrops.flag`).
- T-0044: the old classes go. The placement catalog names the profile each
  enemy is made from by its character (`PlacementCatalog.FoeFor`: a
  `WalkerProfile`, a `FlyerProfile`, which now carries the flyer's size, a
  `HangerProfile`, new, for the hanged thing's health, or a `BossProfile`),
  and `FoeWorld` makes a placement's foe from that. `Walker`, `Flyer`,
  `Hanger` and `Boss`, their death, health bar and mark visuals, the twelve
  enemy prefabs and the catalogs' `boss` and `enemy:<body>` entries are
  deleted; the constants the recipes still read are in `FoeNumbers`, and
  `FoeWorld.Remakes` is gone with the old enemies. Done without the editor:
  `build_prefabs.py` writes the shared catalog and the hanged thing's
  profile, and the garden's catalog got the same profiles.
- T-0045, a follow-up from the #208 review: a killed boss set its
  `boss:<id>` flag, but no placement read it, so the boss stood again after
  a respawn (the old boss did the same). `WorldPlacement.IsDeadBoss` now
  keeps a boss placement empty while its flag is set.

All of G5 is merged (#204 to #210). What is left is
Ihor's playtest of the regions' foes (T-0041 to T-0043 below).

### After G4

Content comes back in this order unless Ihor says otherwise: the story
(`docs/story/PARKED.md`), then art and regions (the parked roadmap below).

### Parked: the region-by-region roadmap (revision 1)

M1 and MG are done and stay as they are. M2 to M8 are parked, not
cancelled: they are the content plan that follows the mechanics.

### M1. Paradise greybox end to end (done 2026-11-08)

Goal: all seven zones exist and the region plays west to east in one run.

- Greybox zones 3 to 7 with `ParadiseLayout` and `ParadiseGreybox`: all
  paths, the 15 save shrines, the encounter spaces, the Warden arena, the
  Low Gate's outer door (the drop into Ruined Earth comes with the Warden
  fight in M4).
- Place the Heaven 1 and Heaven 2 beats in the new region: the `opening`
  and `gate` triggers, Mereth and Ithuriel, the seven story items, the
  feather (zone 3) and the light dash (zone 5), the Making-house trigger.
- The construction-rule checker: an EditMode test that walks each zone's
  main path and fails on a gap, step or fall outside the tables in
  `paradise.md` section 2, and on a missing shrine spacing.
- A scripted playtest that runs the whole region's main path.
- Done when: a 20-minute straight run from zone 1 to the Low Gate's outer
  door works, every beat fires, the checker is green, and a run is on the
  playtest list. Done: T-0001 to T-0005 and T-0011 merged (#139, #140,
  #145, #152, #153, #154); the scripted run reaches the Low Gate in 20.3
  game minutes with every beat fired; the playtest items of T-0002 to
  T-0005 are still Ihor's to play.

### MG. Unity-only repository (done 2026-11-08)

Prove the Unity assets are complete and self-contained, point the remaining
tools at `Assets/`, delete the Godot project (`project.godot`, `scenes/`,
`scripts/`, `levels/`, `resources/`, `godot_assets/`, `addons/`,
`dialogue/`, `tests/`, the Godot tool scripts and importers), and rewrite
the README and architecture docs for one project. Done when: the
repository tests `TheRepositoryHoldsNoGodotProject` and
`UnityCodeNamesNoGodotPath` are green, all Unity tests pass, and the docs
describe a Unity-only repository. Done: T-0007 to T-0010 merged (#148 to
#151); the Godot prototype is in history at the tag `godot-last`
(24035cf). Still open, Ihor's: the GitHub repository description and
topics say Godot.

### M2. Paradise art, zones 3 and 4 (parked)

The Great Vines and the Tallied Fields dressed to the bar zones 1 and 2 set;
zones 1 and 2 revisited only where M1 moved them. Done when: a screenshot per
zone in `docs/screenshots/paradise/` and a play-through with no readability
complaint on hazards or ledges.

### M3. Paradise art, zones 5 to 7

The Terraces, the Making-house Approach and the Low Gate; per-zone URP
Volumes blended at the borders; the zone 6 machinery (moving platforms,
steam vents, timed shutters) and the zone 7 wind, built static in M1; music
and ambience hooks that thin from zone 5 on. Done when: the region reads as
one place from gold to steel blue and the frame budgets (300 draw calls, 12
lights, 2,000 particles) hold.

### M4. Paradise enemies and the Warden

Angel guards and watchers in the encounter spaces per `enemies.md`, the
thorn and light hazards, drops per the economy; the Warden of the Low Gate
fight with its lines and the drop through the gate; the prototype's upgrades
and power-ups placed per `economy.md` and `upgrades.md`. Done when: the
region plays with combat from start to Warden on each difficulty and the
enemy data tests cover the new placements.

### M5. Paradise polish and the first Unity build

Feel and audio passes, a timed full run (target 20 minutes), a performance
pass against the budgets, `Main.unity` booting into the new Paradise with
the prototype Paradise retired, an in-game version string, and a `v0.4.0`
playtest build on GitHub (needs the Unity licence secrets in CI, which is
Ihor's to provide; a playtest build, not a release to players). Done when:
Ihor has played a build of Paradise end to end.

### M6. Ruined Earth: design, then build

M6a: `docs/design/ruined_earth.md` in the shape of `paradise.md`, deciding
what of the hub prototype (dialogue, quests, camp, shop) carries over.
M6b: greybox, beats and NPCs. M6c: art and polish. Enemies light by design.

### M7. Purgatory

Design doc, greybox with the Ferryman and the shaft of names, art, polish.

### M8 onward. The nine circles, two at a time

Following the script's pairing and issues #39 to #43: the Shallows and the
Winds, the Mire and the Furnace, the Seal, the Glass and the Archive, the
Gate Below and the Floor. Each pair is a design-then-build milestone with
its bodies from `enemies.md` and its boss. The clock ending and the Gardener
fight (#20, #31) come last.

### Cross-cutting, folded into milestones as it fits

Unity tests in CI (needs the licence secrets or a self-hosted runner); the
open October design items
(Vials and Church Iron placements, Vael's memory shop, credits text); issue
hygiene as each production region lands.

## Backlog

| Task | Title | Status | Priority | Depends on | Attempts | Thread | PR |
| --- | --- | --- | --- | --- | --- | --- | --- |
| T-0001 | Paradise construction-rule checker | done | 1 | none | 1 | T-0001 implementation | #139 |
| T-0002 | The dialogue pipeline works in Unity: triggers, NPCs and relics talk | done | 2 | none | 1 | T-0002 implementation | #140 |
| T-0003 | Beats of zones 1 and 2 as layout placements | done | 3 | T-0001, T-0002 | 1 | T-0003 implementation | #145 |
| T-0004 | Greybox zones 3 and 4, the Great Vines and the Tallied Fields | done | 4 | T-0001, T-0003 | 1 | Work through the roadmap tasks | #152 |
| T-0005 | Greybox zones 5 to 7, the Terraces, the Making-house Approach and the Low Gate | done | 5 | T-0004 | 1 | Work through the roadmap tasks | #153 |

| T-0006 | Prove the Unity port is complete and reads nothing from Godot | done | 6 | none | 1 | T-0006 implementation | #146 |
| T-0007 | The Python tools stand without the Godot tree | done | 7 | none | 1 | Continue the Godot removal milestone | #148 |
| T-0008 | Godot-format code and reference copies leave Assets/ | done | 8 | T-0006, T-0007 | 1 | Continue the Godot removal milestone | #149 |
| T-0009 | Delete the Godot project | done | 9 | T-0008 | 1 | Continue the Godot removal milestone | #150 |
| T-0010 | The docs describe one Unity project | done | 10 | T-0009 | 1 | Continue the Godot removal milestone | #151 |
| T-0011 | The scripted run of the Paradise main path | done | 11 | T-0005 | 1 | Work through the roadmap tasks | #154 |
| T-0012 | The story is parked behind one switch, with a pointer file | done | 12 | none | 1 | Re-plan the roadmap around mechanics | #167 |
| T-0013 | The mechanics lab: a scene from data, placeholder shapes, a station per existing move | done | 13 | T-0012 | 1 | Re-plan the roadmap around mechanics | #168 |
| T-0014 | Triggers as data: conditions and actions, items as shapes | done | 14 | T-0013 | 1 | Re-plan the roadmap around mechanics | #169 |
| T-0015 | Camera zones | done | 15 | T-0013 | 1 | Re-plan the roadmap around mechanics | #172 |
| T-0016 | Live tuning of the hero's numbers and abilities | done | 16 | T-0013 | 1 | Re-plan the roadmap around mechanics | #173 |
| T-0017 | Measured mechanics: a PlayMode test per existing move | done | 17 | T-0013 | 1 | Re-plan the roadmap around mechanics | #174 |
| T-0018 | Platforms the hero rides | done | 18 | T-0017 | 1 | Re-plan the roadmap around mechanics | #176 |
| T-0019 | Corner correction and the rest of the jump | done | 19 | T-0017 | 1 | Re-plan the roadmap around mechanics | #177 |
| T-0025 | Dropping and slamming through ledges in the regions | done | 19 | T-0018 | 1 | Re-plan the roadmap around mechanics | #179 |
| T-0020 | Platforms that crumble and platforms on a timer | done | 20 | T-0018 | 1 | Re-plan the roadmap around mechanics | #180 |
| T-0021 | Wind and lift | done | 21 | T-0017 | 1 | Re-plan the roadmap around mechanics | #181 |
| T-0022 | Up, ladders and vines | done | 22 | T-0017 | 1 | Re-plan the roadmap around mechanics | #182 |
| T-0023 | Ledge grab, to try and maybe drop | done | 23 | T-0022 | 1 | Re-plan the roadmap around mechanics | #186 |
| T-0024 | Water | done | 24 | T-0017 | 1 | Re-plan the roadmap around mechanics | #185 |
| T-0026 | Training dummy and damage read-out | done | 26 | T-0017 | 1 | Re-plan the roadmap around mechanics | #187 |
| T-0027 | Sword directions: up, down and the pogo | done | 27 | T-0026 | 1 | Re-plan the roadmap around mechanics | #188 |
| T-0028 | Sword feel: combo, push, recoil, hit-stop per attack | done | 28 | T-0027 | 1 | Re-plan the roadmap around mechanics | #192 |
| T-0029 | Holy Light and Smite against the dummies | done | 29 | T-0026 | 1 | Re-plan the roadmap around mechanics | #194 |
| T-0030 | Health, healing and being hurt | done | 30 | T-0026 | 1 | Re-plan the roadmap around mechanics | #195 |
| T-0031 | Things that break | done | 31 | T-0026 | 1 | Re-plan the roadmap around mechanics | #196 |
| T-0032 | A foe in shapes: body, patrol, contact, taking a strike | done | 32 | T-0031 | 1 | Re-plan the roadmap around mechanics | #197 |
| T-0033 | Chase, ambush and the telegraph | done | 33 | T-0032 | 0 | Re-plan the roadmap around mechanics | #198 |
| T-0034 | Shoot and dive | done | 34 | T-0033 | 0 | Re-plan the roadmap around mechanics | #199 |
| T-0035 | Shielded and summon | done | 35 | T-0033 | 0 | Re-plan the roadmap around mechanics | #200 |
| T-0036 | Spawners and encounter rooms | done | 36 | T-0033 | 0 | Re-plan the roadmap around mechanics | #201 |
| T-0037 | A boss pattern as the template | done | 37 | T-0036 | 0 | Re-plan the roadmap around mechanics | #202 |
| T-0038 | The gauntlet: one run through every mechanic | done | 38 | T-0037 | 0 | Re-plan the roadmap around mechanics | #203 |
| T-0039 | The walker's habits as parts: pounce, lunge, hurl, quake | done | 39 | T-0038 | 0 | Rebuild the old enemies | #204 |
| T-0040 | A foe in the world: placement, kills, drops | done | 40 | T-0039 | 0 | Rebuild the old enemies | #205 |
| T-0041 | Walker placements make foes | done | 41 | T-0040 | 1 | Rebuild the old enemies | #206 |
| T-0042 | Flyer and Hanger from parts | done | 42 | T-0041 | 1 | Rebuild the old enemies | #207 |
| T-0043 | The bosses from the boss pattern | done | 43 | T-0042 | 1 | Rebuild the old enemies | #208 |
| T-0044 | The old enemy classes go | done | 44 | T-0043 | 1 | Finish rebuilding old enemies | #209 |
| T-0045 | A killed boss stays dead: its flag keeps its placement empty | done | 45 | T-0044 | 1 | Finish rebuilding old enemies | #210 |
| T-0046 | A test run leaves the TMP font asset `PirataOne 9px.asset` unchanged (today every PlayMode run writes its kerning pairs into it) | in review | 46 | none | 0 | Finish rebuilding old enemies | |

Full task text: project files, `planning/m1-tasks.md` (revision 3, T-0011
added 2026-11-08), `planning/godot-removal-tasks.md` (revision 2, MG),
`planning/g1-mechanics-tasks.md` (G0 and G1, 2026-11-10),
`planning/g2-movement-tasks.md` (G2, 2026-11-10),
`planning/g3-combat-tasks.md` (G3, 2026-11-10) and
`planning/g4-enemies-tasks.md` (G4, 2026-11-12).
Playtest: T-0001 no, T-0002 to T-0005 yes, T-0006 to T-0011 no. T-0001 and T-0002 run in parallel (disjoint
files); the rest are sequential because they share `ParadiseLayout.cs`, the
zone scenes, `ParadiseWorld.asset` and the build settings. T-0006 and
T-0007 run in parallel with M1 (disjoint files); T-0008, T-0009 and T-0010
follow in order.

## Decisions

### D-0001: `main` is the integration branch

- **Decided**: task pull requests merge into `main`, the default branch.
  Merges are squash merges (the repository allows only squash).
- **Why**: `main` has no branch protection or rulesets and nothing deploys
  from it. The only deployment is `release.yml`, which runs on a `v*` tag,
  so merging to `main` never reaches players and the owner's standing
  approval covers it. A separate integration branch would add a second
  merge with no gate behind it.
- **Alternative**: a `develop` branch merged into `main` per milestone.
  Rejected as a second step that verifies nothing new.
- **Undo**: create the integration branch from `main`, point task branches
  at it in the Implementation stage, and change this entry.

### D-0002: region-by-region roadmap, Paradise first

- **Decided**: the roadmap takes Paradise from greybox to a playable Unity
  build (M1 to M5) before any other region is touched. The current
  milestone is M1, Paradise greybox end to end. Heaven 2 stays inside
  Paradise as zones 5 to 7, and Paradise ends at the Low Gate dropping into
  Ruined Earth, as the world does today.
- **Why**: `docs/design/paradise.md` section 7 already orders the work this
  way and the tech base is built for it; one finished region sets the
  quality bar, tools and budgets the other eleven reuse; the greybox is the
  smallest step that makes the whole region playable and testable; and the
  prototype keeps the full story walkable throughout.
- **Alternative**: breadth first, dressing all twelve prototype regions to a
  middling standard, or building enemies and combat depth before more map.
  Rejected because it spreads effort before the bar is known.
- **Undo**: reorder the roadmap; nothing in code depends on the order. Zones
  are separate scenes, so partial Paradise work survives a reorder.

### D-0003: verification runs on the owner's Windows PC through Remote Control

- **Decided**: see `verification`. Threads verify on the Windows PC
  (Be_Quiet_PC, `D:\Dev\descender-game`; the owner moved from his Mac on
  2026-11-06). Cloud threads cannot run the Unity tests
  or, with the current network policy, the CSharpier check; the owner chose
  Remote Control sessions on his machine over widening the cloud network.
- **Alternative**: a cloud environment allowing the .NET and NuGet hosts
  so threads could at least run the format check. Declined by the owner.
- **Undo**: create that environment and move the format check back into
  cloud threads; the Unity tests still need a machine with the editor.
- **Amended by D-0012** (2026-12-08): the Unity tests no longer gate a
  merge, so cloud threads merge on green CI and review; the Windows PC is
  for work that needs the editor.

### D-0012: the Unity tests are opt-in, not a merge gate

- **Decided** (2026-12-08, Ihor): the pre-push hook ran the Unity EditMode and
  PlayMode tests on every push, about ten minutes with the editor closed, and
  every merge waited on it. To speed up delivery the hook now runs only the
  format check, and the tests run on demand (`sh tools/tests/run-unity-tests.sh`)
  from time to time, before a tag, or when something breaks. Tasks merge on
  green CI and the Claude review. The tests are kept and still maintained.
- **Alternative**: keep the gate, or run the tests in CI (needs the Unity
  licence secrets or a self-hosted runner, which the project does not keep).
- **Undo**: make `tools/hooks/pre-push` call `tools/tests/run-unity-tests.sh`
  unconditionally and restore the merge rule in `CLAUDE.md`.

### D-0004: the drop into Ruined Earth comes with the Warden (M4), not M1

- **Decided**: M1's run ends at the Low Gate's outer door, where the `gate`
  trigger plays and a closed floor with a marker says where the drop goes.
- **Why**: the design drops the hero after the boss fight; a cross-world
  hand-off needs the streamer to switch atlases and the save to record its
  world (a save-format change with a tested migration), none of which the
  greybox needs to play end to end.
- **Alternative**: build the hand-off now in T-0005.
- **Undo**: add the hand-off as a task when M4 starts; nothing in M1 blocks it.

### D-0005: Paradise beats are layout data with an idempotent sync

- **Decided**: story triggers, NPCs, relics and feathers are declared per zone
  in `ParadiseLayout` and built as `WorldPlacement`s; `Descender > Paradise >
  Sync placements from layout` adds or updates them by id in an existing scene
  and touches nothing else, so dressed zones keep their art.
- **Why**: "Build new zones" skips an existing scene and "Rebuild zone" loses
  hand edits; a by-id sync is the only way into zones 1 and 2, and it is what
  `docs/ARCHITECTURE.md` means by idempotent tools.
- **Alternative**: place the beats by hand in each scene.
- **Undo**: hand placements still work; the sync only ever adds or moves its own ids.

### D-0006: shrine spacing is "at most 600 tiles, at least 15 shrines"

- **Decided**: the construction-rule checker enforces a 600-tile maximum between
  consecutive save shrines (and from the start to the first); the region holds at
  least 15 shrines (16 planned). This deviates from `docs/design/paradise.md`
  section 2 ("every 400 to 600 tiles, 15 in total").
- **Why**: zones 1 and 2 as built space theirs at 290 to 384, so a 400 minimum
  fails the design's own first zones; the maximum is what protects the player;
  a fixed 15 forced gaps of 750 and 800 in zones 6 and 7.
- **Alternative**: re-space zones 6 and 7 to hold exactly 15 (loses the shrine
  before the Warden arena).
- **Undo**: change the two constants in `ParadiseRules` and the layout tests.

### D-0007: zone 6 machinery and zone 7 wind are static in M1, built in M3

- **Decided**: the greybox builds the surfaces the moving platforms, steam
  vents, timed shutters and wind will occupy as plain decks with markers, so
  the main path is complete and checkable; the mechanics are M3 scope, with
  the art of zones 5 to 7.
- **Why**: they are new runtime mechanics the run does not need; M3 dresses
  those surfaces anyway.
- **Alternative**: build them in M1 (T-0005 grows past one reviewable change).
- **Undo**: move the line from M3 to a new M1 task.

### D-0008: Godot is removed now, alongside M1, not after M5

- **Decided**: milestone MG runs now in parallel with M1 and finishes before
  M2 starts. Deletion is one squash commit after the Unity assets are proven
  complete and self-contained and the tools no longer read the Godot tree.
  No Ihor sign-off is needed: everything deleted stays in git history.
- **Why**: Ihor asked for a Unity-only repository; nothing in Unity reads a
  Godot file (checked by T-0006), so the reference has no remaining technical
  use; the Godot files were last changed on 2026-10-31 and the two trees have
  already diverged (the rebuilt Paradise exists only in Unity), so the
  "behavioural reference" is ageing; two projects in one root confuse agents
  and the review (case-collision rules, `.gdignore`, "do not edit the Godot
  files"); and MG touches no file M1 touches, so it costs M1 nothing.
- **Alternative**: keep the Godot tree until M5 as the roadmap draft had it,
  or move it to a `godot-reference` branch or a separate repository.
  Rejected: a branch is as recoverable as history and adds a thing to
  maintain; a separate repository needs Ihor to create it.
- **Undo**: `git revert` the T-0009 squash commit (and T-0010's if the docs
  should follow); the files come back with their history. The last commit
  with the whole Godot project is the parent of T-0009's merge; T-0009 tags
  it `godot-last` so it is easy to find.

### D-0009: the generated region scenes are hand-owned Unity assets from now on

- **Decided**: `Assets/Scenes/Region_<key>.unity`, `Assets/Data/World.asset`,
  `Assets/Data/Regions/Tiles/*` and `Assets/Prefabs/Props/**` stop being
  generator output. The importer is deleted; a change to a prototype region
  is made in Unity (or by a Unity editor script), like any other scene.
- **Why**: the generator's only input was the Godot scenes; keeping it means
  keeping them. The prototype regions are retired one by one as production
  regions land (M5 retires Paradise), so they will see few edits.
- **Alternative**: keep `import_godot_regions.py` and the Godot scenes as the
  level source until every region is rebuilt. Rejected: that is the
  "after M5 (or later)" plan Ihor just asked to end.
- **Undo**: restore the importer and the Godot scenes from `godot-last` and
  run it; the GUIDs are derived from paths, so the output lands on the same
  ids.

### D-0010: checkpoints are numbered by zone, then west to east

- **Decided** (2026-11-08, coordinator, folded into T-0005): `Sync world from
  scenes` and `ParadiseGreybox.CheckpointOrder` number the save shrines zone
  by zone (the zones' order in `ParadiseLayout.All()`), west to east within a
  zone, instead of top to bottom then left to right.
- **Why**: the y-then-x order interleaved every new zone's shrines with the
  older ones, so building zones 3 and 4 (#152) renumbered the shrines of
  zones 1 and 2 in their scenes, and every later zone would have done the
  same to every scene before it and to the checkpoint index saved in a slot.
  By zone, a new zone only appends.
- **Alternative**: keep the world order and accept the churn in older
  scenes. Rejected: the task rule "scene diffs of earlier zones are empty"
  is worth more than a top-to-bottom numbering nothing reads.
- **Undo**: restore the sort in `SyncWorld` and `CheckpointOrder` and run the
  sync; saves made in the meantime point at other shrines.

### D-0011: mechanics first; the story is parked, not deleted

- **Decided** (Ihor, 2026-11-10): no story work and no art focus for now.
  The order is tools for building mechanics, then movement, combat and
  enemies, in simple shapes. The story elements leave the game behind one
  switch, `Story.StoryMode.Parked`, and `docs/story/PARKED.md` points to
  every part.
- **Why**: the mechanics decide whether the game is fun, and they are
  cheaper to change before content and art are built on them.
- **Alternative**: delete the story placements from the layout and the
  scenes. Rejected: the eleven Paradise beats and the prototype's
  placements would have to be rebuilt by hand, and a switch costs one line
  in `WorldPlacement.ShouldSpawn`.
- **Undo**: `docs/story/PARKED.md`, "Bringing it back".

## Verification

What a task must pass before it merges, and how a thread runs it.

### The checks

| Check | Where it runs | Needs Unity | Command |
| --- | --- | --- | --- |
| EditMode tests (323 after T-0044) | on demand, developer machine; not a merge gate (D-0012) | yes | `sh tools/tests/run-unity-tests.sh` (or `Unity -batchmode -nographics -projectPath . -runTests -testPlatform EditMode -testResults Logs/unity-tests-EditMode.xml -logFile Logs/unity-tests-EditMode.log`) |
| PlayMode tests (159 after T-0044; `ParadiseRunTests` runs the whole region at one physics step per frame, about 20 s real for the 20-minute run, logging its progress every two game minutes) | on demand, developer machine; not a merge gate (D-0012) | yes; `-nographics` except the `[Category("Rendering")]` ones | the script runs them in two launches; alone, the EditMode command with `-testPlatform PlayMode -testCategory "!Rendering"`, then `-testCategory Rendering` without `-nographics` |
| C# format | GitHub Actions `Tests / C# format` on every PR and push to `main`; also the pre-push hook when CSharpier is installed | no | `csharpier check Assets` (CSharpier 1.0.3, needs the .NET SDK) |
| Claude review | GitHub Actions `Claude Code Review / review` on every non-draft PR | no | governed by `REVIEW.md` |
| Python tools | GitHub Actions `Tests / Python tools` on every PR and push to `main` | no | `python3 -I tools/unity/check_tools.py` (every `tools/` module imports and names no Godot path) and `python3 -I tools/unity/build_prefabs.py && git diff --exit-code --stat` (the committed prefabs and assets are the script's own output) |

**A task merges on green GitHub checks (format, Python tools) and a Claude
review with no blocking findings.** The Unity tests do not gate pushes or
merges (D-0012): the owner runs them from time to time, before a tag, or when
something breaks, and a failure found that way becomes a task.

The pre-push hook is installed per clone with `git config core.hooksPath
tools/hooks`. It runs only `csharpier check Assets` (seconds; skipped with a
note when CSharpier is not installed, since CI runs it anyway), plus the Unity
tests when `RUN_UNITY_TESTS=1` is set for that push.

`sh tools/tests/run-unity-tests.sh` runs the Unity tests. It finds the editor
named in `ProjectSettings/ProjectVersion.txt` (6000.6.8f1) under the Unity Hub
folder, or at `UNITY_EDITOR`. It refuses to run while the same project folder
is open in an editor, and says so rather than closing it; a batch-mode editor
left on the project by an earlier run is killed. The tests run headless in
batch mode (`-runTests`, three launches: EditMode and the non-rendering
PlayMode tests with `-nographics`, `[Category("Rendering")]` PlayMode tests
without it, offscreen), each with a 10-minute limit. Test runs make no sound:
`SettingsApplier` holds the listener at zero in any batch-mode run, with
`MuteDuringTests` and `PlayModeAudioOff` as backups. Nor do they take the
keyboard and mouse on Windows: the script starts the editor through
`tools/tests/unity-background.ps1` with its windows hidden, so the console
window the editor opens does not come to the foreground
(`UNITY_TESTS_FOREGROUND=1` starts it directly, the old way). Never start
`Unity.exe` directly on the Windows PC.

The script prints its phase, the time elapsed and the previous run's duration,
and the editor logs are `Logs/unity-tests-<run>.log` in the checkout. To
watch a run from another terminal: `Get-Content <checkout>\Logs\unity-tests-PlayMode.log
-Wait -Tail 20` (PowerShell) or `tail -f`. A run with no log change for 10
minutes, or still running after 10 minutes, is stopped and fails.

Merges do not deploy: only a `v*` tag releases, and tagging needs the owner.

### Where threads run them

- **Cloud threads may push and merge.** The cloud container has no Unity
  editor and its network policy blocks the .NET SDK and NuGet hosts, so
  neither the Unity tests nor CSharpier run there (checked 2026-11-06); CI
  runs the format and Python checks on the pull request instead. A cloud
  thread writes code and docs, says in the pull request that the change was
  not run in Unity, and merges on green CI and review like any other.
- **Remote Control sessions on the owner's Windows PC** (Be_Quiet_PC, in
  `D:\Dev\descender-game`, where Unity 6000.6.8f1 is installed) are for work
  that needs the editor: running the Unity tests on request, importing or
  checking a scene, playtest captures. Install CSharpier there once
  (`dotnet tool install --global csharpier --version 1.0.3`) so the hook's
  format check runs before a push. The Python tool checks run in CI
  (`Tests / Python tools`), so the Windows PC needs no Python.
- **Pull request description** says whether the Unity tests were run for it
  (with the script's summary lines, `unity-tests: EditMode passed (N tests).`,
  when they were) and the CSharpier result if it ran locally.

### Running several threads on one machine

The checkout at `.../descender-game` is the owner's working copy and may be
open in the Unity editor. Threads do not work in it directly:

1. **One git worktree per task**, in a sibling folder:
   `git -C D:\Dev\descender-game worktree add ../descender-task-T-XXXX -b task/T-XXXX origin/main`.
   A worktree is a separate Unity project folder with its own `Library/`,
   `Temp/` and `Logs/` (all gitignored), so it has its own lock file and the
   editor being open on the main checkout does not block it. Remove it when
   the PR is merged: `git worktree remove ../descender-task-T-XXXX`.
2. **The first Unity run in a new worktree imports the whole project**
   (several minutes on the Mac; about a minute on the Windows PC, where the
   whole Unity test run took 1m07s cold and 19 seconds warm; a few GB in `Library/`).
   Reuse a worktree for a task's fix rounds rather than recreating it.
3. **Unity batchmode instances can run concurrently on different project
   folders**, but each is heavy on CPU and memory. Run at most one Unity
   test run at a time on the machine: take a lock before the test script, for
   example `mkdir "$TEMP/descender-unity.lock"` and remove it after, or simply
   push one task at a time. Two instances must never open the same folder.
4. **Shared files**: two tasks must not both touch the same scene, prefab,
   ScriptableObject, project setting or `Packages/manifest.json`; the
   coordinator sequences those tasks.
5. **Hook installation is per checkout**, not per worktree: `core.hooksPath`
   is in the shared `.git/config`, so setting it once in the main checkout
   covers every worktree. Check with `git config core.hooksPath` before the
   first push from a worktree. When the value is an absolute path (as on the
   Windows PC, `D:\Dev\descender-game\tools\hooks`), every worktree runs the
   main checkout's copy of the hook against its own files, so a change to the
   hook takes effect only once the main checkout has pulled it.
6. **Do not copy `Library/` from another checkout to save the first import.**
   It was tried on the Windows PC: the copied script-to-class mapping was
   wrong until `Library/Bee`, `ScriptAssemblies`, `ArtifactDB`,
   `SourceAssetDB` and `Artifacts` were deleted, which is the import itself.
   The first run costs a minute or two there, so the copy is not worth the
   risk of a test run against a stale import.

## Playtest

Open items for the owner to play in the editor. Remove an item when it has
been played and its feedback is in. While the story is parked (D-0011) the
parts of these items about lines, NPCs and relics cannot be played: the
triggers, Mereth, Ithuriel, Old Pell's talk and the examinable items do not
stand. What is left to play is the movement: the runs, the pods, the thorns,
the feather and Wings, the stream gaps, the shrines, the light dash and the
barriers, the cliff descent.

- **T-0013, the mechanics lab.** Descender > Lab > Play (Alt+L) from any
  scene (Descender > Lab > Play Gauntlet starts in the last room), or `lab`
  in the dev console of a running game (the console was missing from the
  game until #208 made it in code; it is in the editor and development
  builds only). The signs over the shapes are drawn at the font's own 9 px
  on whole pixels since #208 (they were 8 px and unreadable); the key
  prompts over doors and NPCs got the same fix. (`lab list` names the
  stations, `lab wings` goes to one). Eleven rooms of plain shapes, one per
  move: run, jump, gaps, wings, dash, wall, glide, ledges, slam, pods,
  spikes. The yellow diamonds by the walls lead to the next and the previous
  room, and each room gives the hero only the abilities its move needs. To
  check: every room can be finished with the move it names, the marks (jump
  height, dash length, one second of running) match what the hero does, the
  camera stays inside the room, and dying puts him back at the room's start.
- **T-0018, platforms.** `lab platforms` in the dev console. A ferry over
  spikes, a riser to a shelf, a ferry the blue switch starts, and a block
  that comes down to the floor. To check: standing and running on each
  feels locked to it, jumping off carries its speed in a way that feels
  right (`tune platformMomentum` 0 to 1, `tune platformLiftMax`), and
  standing under the block costs a heart and puts you beside it.
- **T-0038, the gauntlet.** `lab gauntlet` (the room gives the wings, the
  light dash, Holy Light and Smite). One run, left to right, through
  everything: a step and spikes to jump, a walker between walls, a wall
  only the double jump clears, a chaser, spikes crossed by a ledge, a block
  to cut through, a shooter and a diver, a wall of light, a fight of two
  waves behind shut doors, and a heart at the end. To check: how the
  mechanics feel one after another, where the run drags or spikes in
  difficulty, and whether five hearts are enough to reach the end.
- **T-0039, the old habits.** `lab habits`. Four foes behind low walls: a
  pouncer that leaps from a few steps off, a lunger that runs in and leaps
  short and low, a hurler on a platform that throws from far and backs away
  when you come close, and an armoured slammer whose wave along the floor
  is jumped. To check: each warning is long enough to react to, the leap
  can be stepped under or back from, and the wave reads as something to
  jump.
- **T-0041, the walkers in the regions.** Play Paradise (or any region):
  every imp, brute, hound, hoarder, slug, burned and angel guard now stands
  as a shape in its dust colour with its name and health above it, and plays
  by the lab's rules: a warning before each swing, pounce, lunge, throw and
  wave, a push from every cut, armour on the brute and the slug. To check:
  the regions are still passable and fair with them, their drops still come,
  and whether shapes are acceptable there until the art returns. (The old
  walkers are deleted since T-0044.) Known
  differences from the old walkers: they do not shout their lines
  (`barks`) and do not take a placement's `tint`.
- **T-0042, the flyers and the hanged thing.** The shades, sirens and
  watchers are circles (triangles when they dive) that drift about their
  post, come at you when you are near and, if they dive, hang over you,
  warn and come down. The hanged things in Treachery are tall blocks in the
  air that warn and drop when you walk beneath, lie for a moment and rise
  again; the drop takes two hearts and there is no rope drawn. To check:
  the flyers can be hit and dodged, and the drop's warning is long enough.
- **T-0043, the bosses.** The Warden at the end of Paradise (and every other
  boss) is a large gold diamond that sleeps until you come within about
  eight tiles, warns for a second, then swings, uses its body's move (the
  Warden throws bolts), and charges, in turn. At half health it stops,
  warns, and comes back quicker. Hits never stop or push it. To check: the
  fight is winnable with five hearts, the wake-up distance suits the room,
  and the old boss's leap, smite and the last bosses' rampage, court and
  mirror moves, which are not rebuilt, are not missed.
- **T-0037, the boss template.** `lab boss` (the room gives the wings, Holy
  Light and Smite). Behind shut doors, one armoured foe with twelve health
  in three phases, changing at two thirds and one third: it swings and
  charges; then shoots, charges and calls walkers; then does all three
  faster. It stands orange for a second between phases and takes no harm
  then. To check: whether each attack's warning is readable, whether the
  charge can be jumped or dashed through, and how long the fight is; the
  numbers are in `FoeRecipes.Boss`.
- **T-0036, the arena.** `lab arena` (the room gives the wings, Holy Light
  and Smite). Walking past the first door shuts both; three waves come,
  each marked for 0.7 s where its foes will stand: a walker and a chaser;
  an ambusher, a shooter and a diver; a guard, a brute and a summoner. The
  doors open when the last is dead, and dying puts the fight back to its
  start. To check: whether three waves of this size are a fair fight with
  five hearts, and whether the marks are long enough to get out from under
  a foe that is about to appear.
- **T-0035, shields and summoners.** `lab guard` (the room gives Holy Light
  and Smite). A guard whose shield, on the side it faces, stops a cut and a
  bolt: get behind it while it recovers from a swing, cut down onto it from
  above, or slam it. A summoner that keeps two walkers alive until it is
  killed; a cut during its warning calls the summoning off. To check: that
  getting behind the guard is possible but not free, and the summoner's
  pace (`Summon.cooldown` 3 s, `windup` 0.8 s).
- **T-0034, foes that shoot and dive.** `lab air`. A shooter on a platform
  that aims a bolt at you, a diver that hovers and comes down when you walk
  under it, and a turret whose flat bolts are jumped. To check: the bolt's
  speed against a dash and a jump (`Shoot.speed` 110), the diver's warning
  (0.5 s) and how long it rests on the floor to be hit (`Dive.recover`
  0.3 s). Known and left: a shooter does not check for a wall between you
  and it (the bolt breaks on the wall), and the sword does not cut a bolt.
- **T-0033, foes that attack.** `lab chase`. A chaser that patrols until it
  sees you, comes at nearly twice its walk and swings; an ambusher that
  stands still until you are near, warns and rushes; and an armoured brute
  a cut does not stop, whose swing takes two hearts. Every attack turns the
  foe orange with a `!` for its whole windup. To check: the warning is long
  enough to step back or dash through (`Swing.windup` 0.35 s, 0.6 s for the
  brute), a cut during it calls the swing off, and how far away they see
  you and how soon they give up.
- **T-0032, the first foes.** `lab foes`. One that stands (three cuts), one
  that walks a platform and turns at its edges, one that walks between two
  walls, and a heavy one a cut barely moves. Their touch costs a heart.
  They are shapes with their name and health on them. To check: a cut's
  push and the moment a hit holds them feel right, and their pace.
- **T-0031, things that break.** `lab break` (the room gives Holy Light and
  Smite). A block three cuts break, leaving some light; one only the slam
  breaks, leaving a heart; one over spikes only a bolt breaks, opening
  the door. Leaving the room and coming back rebuilds them. To check:
  each breaks to its own strike and to no other, and the number of cuts
  feels right.
- **T-0030, being hurt and healing.** `lab hurt`. A dummy that hits back
  every second and a half inside the box drawn around it, spikes, and a
  corner to heal in. The rules as they stand: a hit costs its damage,
  throws him away from what hit him and leaves him safe for a while;
  spikes cost a heart and put him back on the last safe ground with no
  throw, and wait out that safe time too; a heal needs him standing with
  a charge and a missing heart, takes its time, and a hit during it stops
  it without spending the charge. To check: the safe time (`tune
  invulnerableTime`), the throw (`tune knockback`, `hurtTime`), the heal
  (`tune healTime`, `healAmount`, `maxHealCharges`). To decide: whether a
  heal should be allowed in the air, and whether spikes should hurt
  through the safe time.
- **T-0029, Holy Light and Smite.** `lab light` (the room gives both). Cast
  at the dummy from the two marks: one is in the bolt's range, one is not.
  A target over spikes that only a bolt sets off opens the first door; a
  plate that only the slam sets off opens the second, with a dummy inside
  the shock and one outside it. To check: the bolt's numbers (`tune
  boltSpeed`, `boltRange`, `boltDamage`, `boltPush`, `castCooldown`) and
  the slam's (`tune slamReach`, `slamDamage`, `slamPush`).
- **T-0028, the sword's feel.** `lab sword`, the dummy on the floor. Three
  presses in a row are a combo: the third cut is slower, hits harder and
  pushes the dummy farther (its read-out says the damage and how far it
  slid; it goes home after a rest). A cut that lands shoves him back a
  little (holding forward wins most of it back at once: say if it should
  hold him longer). A dash ends a swing early; a jump does not. To check: the
  rhythm (`tune comboWindow`, `comboCuts`, `finisherTimeScale`), the
  weight (`tune attackPush`, `finisherPush`, `attackRecoil`,
  `finisherHitStop`), and which cancels feel right (`tune
  dashCancelsAttack`, `jumpCancelsAttack`, `attackCancelFrom`).
- **T-0027, the sword's aim.** `lab sword` (no slam there, so down and
  attack is the cut). Up and attack cuts upward: a dummy overhead that the
  cut ahead cannot reach. Down and attack in the air cuts downward, and a
  cut that lands bounces him: a row of dummies over spikes to cross by
  bouncing. To check: the bounce height and the spacing feel right (`tune
  pogoHeight`), the two boxes reach what they look like they should
  (`tune attackUpSize`, `attackDownSize` and their offsets). To decide:
  with Smite owned, down and attack is the slam; `tune downAttackSlams
  off` makes it the cut, to try both.
- **T-0026, training dummies.** `lab dummy` (the room gives the wings,
  the bolt and the slam). Each dummy shows the last hit (what it was and
  its damage), the count and total, and the damage a second over three
  seconds. One to stand at, one overhead for a swing in the air, one to
  slam beside, a pair that mark the end of the blade's reach, and one to
  cast at. To check: the numbers read well while fighting, and the reach
  pair matches what the swing looks like it should hit.
- **T-0023, ledge grab (a trial).** `lab grab`, the only place it is on;
  elsewhere `tune ledgeGrab on` turns it on. Jump beside a wall a little
  higher than a jump and hold towards it: on the way down he catches the
  corner and hangs. Up or jump climbs onto it, down lets go. To decide:
  whether catching ledges suits the game. If yes it becomes a setting or
  an ability and gets an animation; if no it is removed. `tune
  ledgeGrabReach` is how far below his head the corner can be.
- **T-0024, water.** `lab water`. A tank to jump into, sink in, swim
  across with strokes (jump, again and again) and jump out of at the
  surface, and a column of water entered at its foot that strokes take
  him up to a shelf. To check: sinking and the strokes feel like water
  (`tune water` shows the six numbers), and getting out at the surface is
  never a fight.
- **T-0022, climbing.** `lab climb`. Up (W, the up arrow, the stick or the
  d-pad) with his feet on a ladder or a vine takes hold; up and down
  climb, left and right move across a wide vine; jump alone lets go with
  a hop, a side and jump leaps off; at the top he steps off onto the
  ledge, and down on that ledge climbs back. To decide: W and the up
  arrow are also jump, so on the keyboard jumping in front of a ladder
  with them takes hold instead (space still jumps), and while climbing
  they climb and do not let go. Say if up should be its own key.
- **T-0021, wind.** `lab wind` (the room gives the glide). A corridor with
  the wind in his face, a gap wider than a jump that a gust at his back
  carries him over, and a shaft whose lift only bobs him until he glides
  in it, which carries him up to the shelf. To check: the drifting marks
  say which way and whether it blows, running against the wind feels like
  wind and not like mud, and the lift is found without being told.
- **T-0020, platforms that do not stay.** `lab timing`. Three platforms
  over spikes that shake and drop out once stood on, four that blink one
  after another, and a bridge the blue switch brings and takes away. To
  check: the shake and the blink say clearly enough what is about to
  happen, the times feel fair (they are fields on each piece), and
  nothing ever comes back on top of him.
- **T-0025, ledges in the regions.** In Paradise, stand on any one-way
  ledge and press down and jump: he drops through it. With Smite, a slam
  from above a ledge goes through it to the ground. Neither worked before.
- **T-0019, corners.** `lab corners`. Three low ceilings whose corner hangs
  over a mark by a few pixels: stand on each mark and jump. The first two
  let him slip past, the third stops him. Then two steps a little higher
  than a jump: holding towards the first puts him on top, the second does
  not. To check: neither help is noticed when it happens, and
  `tune cornerCorrection` and `tune ledgeCatch` (pixels) change how much.
- **T-0016, live tuning.** In a game or the lab, open the dev console
  (the grave key). `tune` sums up; `tune jump` shows the jump numbers;
  `tune jumpHeight 90` sets one and the hero plays with it at once; `tune
  reset` goes back; `tune panel` shows a page of numbers down the right of
  the view, with changed ones in yellow, and the bracket keys turn its
  pages; `ability wings on` (or `all on`) gives an ability whatever the
  room allows. In the editor `tune save` writes the changed numbers into
  `PlayerTuning.asset`. To check: the numbers you settle on (write them
  down or save them), that the panel is readable at this size, and that a
  save made after forcing an ability does not keep it.
- **T-0015, camera zones.** `lab camera` in the dev console (the last room
  of the lab). On the plateau, under the low roof the view's height stays
  put through a jump; at the edge the view drops to show the landing; in the
  arena below it pulls back to show half as much again. To check: each
  change comes in and goes out smoothly with no pop, the pulled-back view
  still looks right (it changes the pixel-perfect camera's resolution), and
  the amounts feel right (5 units down, 1.5 times out, half a second). In a
  scene: add a `CameraZone` component to an empty object and set its size.
- **T-0014, items and triggers.** `lab items` in the dev console (or the
  last room of the lab). Walking on shows a line; the lilac circle grants
  Wings, the pink one a heart, the triangle the Lit Blade, the small square
  some light; the wall needs the double jump; the gold diamond is a key; the
  door says it is locked without the key and opens with it; striking the red
  square brings a bridge and takes it away; pressing interact at the blue
  square starts and stops a lift. Riding the lift is not tuned yet (moving
  platforms are G2). To check: each of these does what it says, and coming
  back into the room puts everything back. In a scene: GameObject >
  Descender > Trigger zone makes a placeholder, and its inspector lists the
  actions with an "Add action" button.
- **T-0002, the dialogue pipeline (PR #140).** In `Main.unity`, after New
  Game: the opening lines play at the start, the gate lines play at the goal
  gate, Old Pell talks in the hub, and Tobiah's token can be examined (its
  lines play and it is gone afterwards).
- **T-0003, the beats of zones 1 and 2.** In `ParadiseMain.unity`, after New
  Game: the opening lines play as Ansel wakes, Mereth stands by her tree in
  the Orchard and talks (and says something else when asked again), and
  Tobiah's token in the root hollow below her can be examined, reads its
  lines and is gone (`item:token` set). No white, pink or orange beat flags
  remain at those three spots.
- **T-0004, zones 3 and 4.** In `ParadiseMain.unity`, after New Game: run
  from the start through the Great Vines to the Tallied Fields without a
  jump the hero cannot make (the branch runs and the trunk climbs by pod);
  the thorns on the moss floors hurt and are the only red thing; the feather
  at the top of the Crown Vine grants Wings and the descent off the top into
  zone 4 flows on double jumps; the 7-tile stream gaps need Wings; the
  ledger page in the keeper's hut can be examined; Ithuriel talks by the
  Field Shrine (and says something else when asked again); the shrines at
  about x 1,750, 2,250, 2,580, 3,150 and 3,650 save.
- **T-0005, zones 5 to 7, the whole run.** In `ParadiseMain.unity`, after
  New Game: a straight run from the start to the Low Gate's outer door,
  timed against the 20-minute target (7,500 tiles at 6.25 tiles/s is 20
  minutes of running); the terraces climb in steps the hero makes; the two
  light barriers on the shortcut ledges stop him until the light dash at x
  4,700, after which he dashes through one and across the 9-tile gaps; the
  tally stone, prayer card and glove can be examined; the `makinghouse`
  lines play where the door comes into view; the basin shard is in the
  drain below the pipes; the cliff ledges descend without a killing fall;
  the `gate` lines play at the outer door and the floor there is closed.
