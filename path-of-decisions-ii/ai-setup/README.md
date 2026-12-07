# AI setup and maintenance

Everything technical lives here. You don't need any of it to use the hub; open it from the [main page](../README.md).

| In this folder | What it's for |
|---|---|
| `README.md` | This guide |
| `hub-notes.md` | Version history and how the hub works. Your AI reads it. |
| `tools/check_data.py` | Checks the data files before you publish them |
| `tools/build_data.py` | Rebuilds the data files |
| `tools/build_single.py` | Builds the one-file copy (`Path-of-Decisions-II-v….html`) |

---

## 1. Connect an AI inside the app

Optional. It writes character names for you, and with a Claude key or OpenRouter it also researches builds. Without one, names come from a built-in generator.

Open **Settings › AI** (or **Connect AI** on the demo tips) and pick one:

- **Claude (API key):** sign in at [platform.claude.com](https://platform.claude.com/settings/keys), open **Settings › API keys**, create a key and paste it. The API is paid per use and billed separately from a Claude plan.
- **OpenRouter:** one key for models from OpenAI, Google, Anthropic and others. Create a key at [openrouter.ai](https://openrouter.ai/settings/keys), paste it, press **Test**, then pick a model. Use this for OpenAI models: OpenAI's own API doesn't accept requests from web pages.
- **Ollama** or **LM Studio**, on your own computer: free and private. Start it with a model downloaded, press **Test** and pick the model. LM Studio needs **Enable CORS** turned on in its server settings. If Ollama can't be reached from the online version, set `OLLAMA_ORIGINS` to `https://firexiv.github.io` and restart Ollama.
- **Another service:** anything that uses the OpenAI chat format and accepts requests from web pages. Enter its address, key and model.

**Test** sends one tiny request and says plainly what's wrong if it fails. Keys stay in your browser and go only to the service you picked. Set a spending limit on any paid key.

### Research

**Research** on a class or ascendancy page (Ideas) searches the web for guides and videos for the league you have open: up to 5 guides and 5 videos per ascendancy, or every ascendancy of a class from the class page. Finds go straight into the list, marked **Your AI**. Don't want one? Its ⋯ menu › **Remove**.

- It needs a **Claude key** or **OpenRouter**, the two that can search the web from the app. Local models and other services can't; Research says so.
- Before each run it shows what it may use: up to 5 web searches per ascendancy (with a Claude key, about $0.01 each), plus the AI's own use.
- It only searches Maxroll, Mobalytics, poe.ninja, poe2db, the PoE2 wiki, the official site and YouTube, and keeps a link only if that page came back from the search itself. Each find carries its league, patch and the date it was found. Finds made before a league starts are marked pre-launch; finds with missing details are marked unconfirmed.
- **Add a link › Fill in from the page** reads a guide or video and fills in the title, class, ascendancy, main skill and a short reason. Check it before you save.
- When a data update later brings the same link, it replaces your AI's copy.

---

## 2. Keep your own copy's data current with a Claude project

With a Claude project you can research builds, refresh poe.ninja numbers and add new leagues for your own copy. Claude hands back updated data files; you swap them in. (Prefer not to? **Update data** in the app takes the maintainer's data.)

You need a Claude account with Projects. Web search must be on, and reading poe.ninja works best with Claude in Chrome.

### Set up the project

1. In Claude, create a project named **Path of Decisions II**.
2. Add these files from your copy to the project's knowledge: `ai-setup/README.md`, `ai-setup/hub-notes.md`, `ai-setup/tools/check_data.py`, `app/data/hub-data.js`, and the pack for each league you care about from `app/data/leagues/`.
3. Open the project's instructions and paste the block below.
4. Start a chat in the project and use the commands further down.

```text
This project maintains the data for my copy of Path of Decisions II, a Path of Exile 2 build hub that runs in the browser.
The data lives in app/data/hub-data.js (leagues, classes, list of packs) and one pack per league in app/data/leagues/<league>.js (builds, ladder, supports). Format and fields: ai-setup/README.md › Data format. My characters and plans are not in it and never need touching.

Rules
- Never invent game facts: skill or support gem names, ascendancy nodes, numbers, tiers, patch dates. Look them up, cite the source, say when something is unconfirmed.
- Never present pre-1.0 (0.x) data as current 1.0 data. Every build, ladder and league entry carries its league or patch and the date it was checked.
- Never copy guide text. Write rationales in your own words and link out. Never recreate the passive skill tree.
- Sources: poe.ninja for play rates and supports; Maxroll, Mobalytics, poe2db, poe.ninja and other reputable guide sites; YouTube for videos. Never Fextralife, SEO content farms, AI-written listicles, or currency/RMT seller blogs.
- Never remove builds or leagues unless I ask. Add new ones, update changed ones.
- When done, give me each changed file complete, as a file: app/data/hub-data.js, plus any league pack you changed. Set "version" to today's date (YYYY.MM.DD, add .1, .2 for a second release that day) in hub-data.js, in each changed pack, and in that pack's entry in the packs list; set "at" to today; update the pack's build count. Check the files against ai-setup/tools/check_data.py's rules. Then list what changed in a few lines.

Commands
- "Refresh <league | class | ascendancy>": find up to 5 written guides and 5 videos per ascendancy for that scope (3 top by views, 2 lesser-known with a clear reason). Skip links already in the file.
- "Ladder update": read poe.ninja's builds page for the current league and replace ladder/<league> (classes, ascendancies, skills at 0.5%+, top skills per ascendancy). Keep the previous shares in "prev".
- "Supports <skill | top 30>": read the linked supports for those skills on poe.ninja into supports/<league>--<skill>.
- "Patch update": add the new league with its pinnacles, challenges and reward track and an empty pack, mark the previous league ended, and recheck class and ascendancy info against the patch notes.
- "Add link <url>": read it and add it as a build lead with the right class, ascendancy and main skill.
```

### Swap in the new data

1. Download the files Claude gives you.
2. Replace the matching files in your copy: `app/data/hub-data.js`, and each pack in `app/data/leagues/`.
3. Set `"data"` in `app/version.json` to the new version.
4. If you have Python, run `python3 ai-setup/tools/check_data.py` and fix anything it lists as an error. (Or paste its output to Claude.)
5. Reload the page. Settings › Data shows the new version.

If your copy runs from your own GitHub repository, commit the files instead; **Update data** then picks them up on every device, and GitHub runs the check for you.

---

## 3. Publish your own copy on GitHub

### Layout

```
path-of-decisions-ii/
  Path of Decisions II.html   opens app/ (the file people double-click)
  README.md                   the one-screen front page
  app/                        the app: index.html, config.js, js/, data/, art/, fonts/, icons/,
                              manifest.json, sw.js (offline), version.json, LICENSE
  ai-setup/                   this folder
.github/                      at the top of the repository
  workflows/pod2-check-data.yml        runs check_data.py when data changes
  workflows/pod2-release.yml           makes the release for each new app version
  ISSUE_TEMPLATE/pod2-suggest-build.yml  the Suggest a build form
```

### Steps

1. Create a public repository. Put the project folder in it (or its contents at the top).
2. In `app/config.js`, set `repo: 'your-name/your-repo'`, `dir` to the project folder's name (or `''` if it sits at the top), and keep `appDir: 'app'`. Add `tipUrl` if you have a support page.
3. Copy the files from `.github/` to the top of the repository and fix the folder name in them (or remove it if the project sits at the top).
4. To get a web link: repository **Settings › Pages**, set **Source** to *Deploy from a branch*, pick `main` and `/ (root)`, and save. The app is then at `https://<you>.github.io/<repo>/<folder>/app/`.

### Release new data

1. Update the data (see part 2). Give it a new `version` in `YYYY.MM.DD` form (add `.1`, `.2` for a second release that day) in `app/data/hub-data.js` and in each changed pack, both in its file and in the `packs` list.
2. Set `"data"` in `app/version.json` to the same version.
3. Run `python3 ai-setup/tools/check_data.py` and fix any errors.
4. Commit. Everyone's **Update data** picks it up, and only changed packs download.

### Release a new app version

1. Bump `APP` in `app/js/local.js`, `"app"` in `app/version.json`, and `CACHE` in `app/sw.js` (so installed copies refresh).
2. Add a changelog line to `ai-setup/hub-notes.md` starting `- v<version> <date>:`.
3. Commit to `main`. When `"app"` is new, the **Release** workflow publishes `pod2-v<version>` with the one-file copy and a zip of the project folder.

To build the one-file copy by hand: `python3 ai-setup/tools/build_single.py`.

---

## Data format

Format 2 splits the data in two.

- `app/data/hub-data.js` is one line: `window.PD2_DATA={...};` holding `{ format: 2, version, at, collections: { meta, leagues, classes }, packs: { <leagueId>: { version, file: "data/leagues/<leagueId>.js", builds: <count> } } }`.
- `app/data/leagues/<leagueId>.js` is one line: `window.PD2_PACK({...});` holding `{ league: <leagueId>, version, collections: { builds, ladder, supports } }`. The app loads a pack when that league is opened.

`version` looks like `2026.12.11` or `2026.12.11.1`; `at` is a date like `2026-12-11`. Each collection is an object of documents keyed by id.

- **meta**: `settings` { defaultLeague, league, patch, patchDate, prelaunch, checkedAt }, `art` { credit, creditLong, classes{id:{a,t,b,pos}}, asc{id:{a,t,b,pos}} }, `data` { version, at, notes }.
- **leagues/<id>**: { name, patch, ninja (poe.ninja slug), status: current | upcoming | ended, order (higher is newer), start?, demo?, banner? {a, s, pos, credit}, progress? { pinnacles[{id,name,where}], challenges[{id,name,req}], rewards[{n,text}], src[{name,url}], at, note } }.
- **classes/<id>**: { name, order, identity, attrs[], weapons[], patch, checkedAt, src[], status? ("later" = not in this version), ascendancies[{ id, name, summary, keyNodes[], status ("", "new", "reworked", "secret"), wiki }] }.
- **builds/<id>**: leads are { kind: "lead", league, patch, classId, ascId, mainSkill, ninjaSkill? ("" when the main skill is not a gem name), name, title (the source's own title), url, site, source: guide | video, creator, published, views? (videos), pick: top | wildcard, rank, rationale (own words), note?, tags[], status, confidence, checkedAt }. Full builds add { kind: "full", summary, playstyle, pros[], cons[], stages[{ id, label, skills[{gem, role, supports[]}], gear[], passives, swap, tip, tree }], links{guides[], trees[], pob} }.
- **ladder/<leagueId>**: { league, name, patch, at, total, classes[{id,name,count,share,rank,top}], asc[{id,name,classId,count,share,rank}], skills[{name,share}], ascSkills{ascId:[{name,share}]}, prev?{asc{},classes{}}, src[], method }.
- **supports/<leagueId>--<skill-slug>**: { league, skill, at, chars, sup[{name,share}] (top 10), src }.

Builds belong to a league through their `league` field. Ids are lowercase with dashes. Paths inside the data (`file`, art) are relative to `app/`.

## Credits

- Build data: [poe.ninja](https://poe.ninja) (play rates and supports), guides from [Maxroll](https://maxroll.gg/poe2) and [Mobalytics](https://mobalytics.gg/poe-2), video listings via [poebuilds.cc](https://poebuilds.cc), challenges from [poe2db](https://poe2db.tw). Each build links to its source.
- Class and ascendancy art: Grinding Gear Games. Castle header: AI-generated artwork. Map background, icons, app icon and weapon emblems: original to this project.
- Fonts: Cinzel, Alegreya and Alegreya Sans, under the SIL Open Font License (`app/fonts/OFL.txt`).
- Code: MIT License (`app/LICENSE`). The art and the castle header are not covered by it; see `app/art/ARTWORK.md`.
