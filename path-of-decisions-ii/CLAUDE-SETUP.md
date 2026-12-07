# Keep your copy current with Claude

Path of Decisions II works best with your own AI. With a Claude project you can research builds, refresh poe.ninja numbers and add new leagues for your own copy, on your schedule. Claude hands back updated data files; you swap them in. (Prefer not to? **Update data** in the app takes the maintainer's data from GitHub.)

You need a Claude account with Projects. Web search must be on, and reading poe.ninja works best with Claude in Chrome.

This is separate from **Settings › AI** in the app, which connects an AI for character names and quick research inside the app (see README › Your AI). Research in the app adds finds to your own browser only; this project changes the data files everyone gets.

## Set up the project

1. In Claude, create a project named **Path of Decisions II**.
2. Add these files from your copy to the project's knowledge: `CLAUDE-SETUP.md`, `hub-notes.md`, `tools/check_data.py`, `data/hub-data.js`, and the pack for each league you care about from `data/leagues/` (for 1.0, the Conquerors of Wraeclast pack once it exists).
3. Open the project's instructions and paste the block below.
4. Start a chat in the project and use the commands further down.

```text
This project maintains the data for my copy of Path of Decisions II, a Path of Exile 2 build hub that runs in the browser.
The data lives in data/hub-data.js (leagues, classes, list of packs) and one pack per league in data/leagues/<league>.js (builds, ladder, supports). Format and fields: CLAUDE-SETUP.md › Data format. My characters and plans are not in it and never need touching.

Rules
- Never invent game facts: skill or support gem names, ascendancy nodes, numbers, tiers, patch dates. Look them up, cite the source, say when something is unconfirmed.
- Never present pre-1.0 (0.x) data as current 1.0 data. Every build, ladder and league entry carries its league or patch and the date it was checked.
- Never copy guide text. Write rationales in your own words and link out. Never recreate the passive skill tree.
- Sources: poe.ninja for play rates and supports; Maxroll, Mobalytics, poe2db, poe.ninja and other reputable guide sites; YouTube for videos. Never Fextralife, SEO content farms, AI-written listicles, or currency/RMT seller blogs.
- Never remove builds or leagues unless I ask. Add new ones, update changed ones.
- When done, give me each changed file complete, as a file: data/hub-data.js, plus any league pack you changed. Set "version" to today's date (YYYY.MM.DD, add .1, .2 for a second release that day) in hub-data.js, in each changed pack, and in that pack's entry in the packs list; set "at" to today; update the pack's build count. Check the files against tools/check_data.py's rules. Then list what changed in a few lines.

Commands
- "Refresh <league | class | ascendancy>": find up to 5 written guides and 5 videos per ascendancy for that scope (3 top by views, 2 lesser-known with a clear reason). Skip links already in the file.
- "Ladder update": read poe.ninja's builds page for the current league and replace ladder/<league> (classes, ascendancies, skills at 0.5%+, top skills per ascendancy). Keep the previous shares in "prev".
- "Supports <skill | top 30>": read the linked supports for those skills on poe.ninja into supports/<league>--<skill>.
- "Patch update": add the new league with its pinnacles, challenges and reward track and an empty pack, mark the previous league ended, and recheck class and ascendancy info against the patch notes.
- "Add link <url>": read it and add it as a build lead with the right class, ascendancy and main skill.
```

## Swap in the new data

1. Download the files Claude gives you.
2. Replace the matching files in your copy: `data/hub-data.js`, and each pack in `data/leagues/`.
3. Set `"data"` in `version.json` to the new version.
4. If you have Python, run `python3 tools/check_data.py` from the folder and fix anything it lists as an error. (Or paste its output to Claude.)
5. Reload the page. Settings › Data shows the new version.

If your copy runs from your own GitHub repository with `config.js` pointing at it, commit the files instead; **Update data** then picks them up on every device, and GitHub runs the check for you.

## Data format

Format 2 splits the data in two.

- `data/hub-data.js` is one line: `window.PD2_DATA={...};` holding `{ format: 2, version, at, collections: { meta, leagues, classes }, packs: { <leagueId>: { version, file: "data/leagues/<leagueId>.js", builds: <count> } } }`.
- `data/leagues/<leagueId>.js` is one line: `window.PD2_PACK({...});` holding `{ league: <leagueId>, version, collections: { builds, ladder, supports } }`. The app loads a pack when that league is opened.

`version` looks like `2026.12.11` or `2026.12.11.1`; `at` is a date like `2026-12-11`. Each collection is an object of documents keyed by id.

- **meta**: `settings` { defaultLeague, league, patch, patchDate, prelaunch, checkedAt }, `art` { credit, creditLong, classes{id:{a,t,b,pos}}, asc{id:{a,t,b,pos}} }, `data` { version, at, notes }.
- **leagues/<id>**: { name, patch, ninja (poe.ninja slug), status: current | upcoming | ended, order (higher is newer), start?, demo?, banner? {a, s, pos, credit}, progress? { pinnacles[{id,name,where}], challenges[{id,name,req}], rewards[{n,text}], src[{name,url}], at, note } }.
- **classes/<id>**: { name, order, identity, attrs[], weapons[], patch, checkedAt, src[], status? ("later" = not in this version), ascendancies[{ id, name, summary, keyNodes[], status ("", "new", "reworked", "secret"), wiki }] }.
- **builds/<id>**: leads are { kind: "lead", league, patch, classId, ascId, mainSkill, ninjaSkill? ("" when the main skill is not a gem name), name, title (the source's own title), url, site, source: guide | video, creator, published, views? (videos), pick: top | wildcard, rank, rationale (own words), note?, tags[], status, confidence, checkedAt }. Full builds add { kind: "full", summary, playstyle, pros[], cons[], stages[{ id, label, skills[{gem, role, supports[]}], gear[], passives, swap, tip, tree }], links{guides[], trees[], pob} }.
- **ladder/<leagueId>**: { league, name, patch, at, total, classes[{id,name,count,share,rank,top}], asc[{id,name,classId,count,share,rank}], skills[{name,share}], ascSkills{ascId:[{name,share}]}, prev?{asc{},classes{}}, src[], method }.
- **supports/<leagueId>--<skill-slug>**: { league, skill, at, chars, sup[{name,share}] (top 10), src }.

Builds belong to a league through their `league` field. Ids are lowercase with dashes.
