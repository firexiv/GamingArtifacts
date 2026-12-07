# Path of Decisions II

**Open the hub: [firexiv.github.io/GamingArtifacts/path-of-decisions-ii](https://firexiv.github.io/GamingArtifacts/path-of-decisions-ii/)**

A Path of Exile 2 build planner and character tracker that runs in your browser. Browse classes, ascendancies, guides and videos, see what the ladder plays, and keep track of every character you have going: what's active, what's next, and which pinnacles and challenges you've done.

It works best with your own AI, Claude or any other provider. If you'd rather not, it runs on its own and takes data updates from this repository.

Fan-made and free. Not affiliated with or endorsed by Grinding Gear Games.

## Use it

**Online:** open the link above. Nothing to install, no account.

**From a file:** open this repository's [Releases](https://github.com/firexiv/GamingArtifacts/releases), download the latest **Path of Decisions II** zip, unzip it, and open `index.html` in your browser.

**On your phone:** open the online link, then use your browser's **Add to Home Screen** (Safari: Share button; Chrome: ⋮ menu). It opens like an app and works offline after the first visit.

The first time it opens, you see a demo: a sample profile with characters on 0.5.5 (Forbidden Rites) data. Look around, then press **Start with 1.0** to clear the samples and set up your own profile for Conquerors of Wraeclast. Right after your first profile, it offers to connect your AI. That step is optional; **Skip** it and connect later in **Settings › AI**.

## What's in it

- **Dashboard:** each profile's current character, active, parked and retired characters, and the league's pinnacles and challenges as a checklist.
- **Plans:** characters with goals and notes, saved builds, names, league goals, and a journal.
- **Ideas:** class › ascendancy › guides and videos, with likes, archives and your own ideas. **Research** finds more with your AI.
- **Metrics:** poe.ninja play rates as tiers by class, ascendancy and skill, plus the supports players link most.

Up to 10 profiles, so you can track the people you play with on the same device. A **group** (Settings › Profiles › New group) shows chosen profiles side by side. **All** shows everyone; hide it in Settings if you don't use it.

## Your data

Everything you enter stays in this browser. Nothing is sent anywhere unless you press **Update data** or use an AI.

- **Settings › Backup › Download backup** saves a file with all your profiles, characters, plans and screenshots.
- **Restore** loads that file on another device or browser. It replaces what's there.
- Clearing your browser's site data deletes your entries, so keep a backup.
- **Header picture:** Settings › League › **Upload** puts your own picture in that league's header. It stays in this browser and goes with your backups.

### Share with a friend

- **Share a character:** its ⋯ menu › **Share character** gives a code to paste anywhere. **Copy as text** gives a readable summary instead.
- **Share a plan:** Settings › Share › **Share plan** packs a profile's characters, saved builds and ideas for the current league into one code.
- **Import a code:** Settings › Share › **Import a code**, paste, check what it holds, pick the profile, and import. Builds the other person has that you don't arrive as ideas.

Codes hold only what you share: no other profiles, no screenshots, no AI keys.

## Updates

- **Update data** (Settings › Data) pulls the latest builds, numbers and leagues from this repository. Your characters and plans stay as they are. **What's new** lists what the update added; **Undo update** goes back to the data you had before.
- When a new app version is out, a dot appears on the Settings button and the footer says so. Online it updates by itself (close and reopen it once). If you opened it from a file, download a backup first, then get the new zip from Releases, replace the old files, and open it again.

## Your AI

Connecting an AI is optional. It writes character names for you, and with a Claude key or OpenRouter it also researches builds. Without one, names come from a built-in generator and data updates come from this repository.

Open **Settings › AI** (or **Connect AI** on the demo tips). Pick one:

- **Open in Claude** (easiest, when offered): opens a shared copy of the hub inside Claude. No key; it runs on your own Claude account. Your characters don't move over by themselves, so bring them with **Settings › Backup**. Research isn't available there.
- **Claude (API key):** sign in at [platform.claude.com](https://platform.claude.com/settings/keys), open **Settings › API keys**, create a key and paste it. The API is paid per use and billed separately from a Claude plan.
- **OpenRouter:** one key for models from OpenAI, Google, Anthropic and others. Create a key at [openrouter.ai](https://openrouter.ai/settings/keys), paste it, press **Test**, then pick a model from the list. Use this for OpenAI models: OpenAI's own API doesn't accept requests from web pages.
- **Ollama** or **LM Studio**, on your own computer: free and private. Start it with a model downloaded, then press **Test** and pick the model. LM Studio needs **Enable CORS** turned on in its server settings. If Ollama can't be reached from the web version, set `OLLAMA_ORIGINS` to `https://firexiv.github.io` and restart Ollama.
- **Another service:** anything that uses the OpenAI chat format and accepts requests from web pages. Enter its address, key and model.

**Test** sends one tiny request and tells you plainly what's wrong if it fails. Keys stay in this browser and go only to the service you picked. Set a spending limit on any paid key.

### Research

**Research** on a class or ascendancy page (Ideas) searches the web for guides and videos for the league you have open: up to 5 guides and 5 videos per ascendancy. On a class page it does every ascendancy of that class. New finds go straight into the list, marked **Your AI**. Don't want one? Its ⋯ menu › **Remove**.

- It needs a **Claude key** or **OpenRouter**, the two that can search the web from here. Local models (Ollama, LM Studio), other services and the Claude copy can't, so Research tells you so instead.
- Each run says what it may use before it starts: up to 5 web searches per ascendancy (with a Claude key, about $0.01 each), plus the AI's own use.
- It only searches Maxroll, Mobalytics, poe.ninja, poe2db, the PoE2 wiki, the official site and YouTube, and it keeps a link only if that page came back from the search itself, so links can't be made up. Each find carries its league, patch and the date it was found. Finds made before a league starts are marked pre-launch, and finds with missing details are marked unconfirmed.
- **Add a link** can fill itself in: paste a guide or video link and press **Fill in from the page** to get the title, class, ascendancy, main skill and a short reason. Check it before you save.
- Builds that arrive later with **Update data** replace your AI's copy of the same link.

To have Claude keep your own copy's data current (new builds, numbers, patch updates), see [CLAUDE-SETUP.md](CLAUDE-SETUP.md). That works with any copy, whether or not you connect an AI in the app.

## Suggest a build

Found a good guide or video? Use **Suggest a build** on any class or ascendancy page, or open an issue in this repository with the **Path of Decisions II: suggest a build** form. Accepted suggestions arrive with the next data update.

## For the maintainer

### Folder layout

This repository holds several projects, one per folder. Path of Decisions II lives in `path-of-decisions-ii/`; its two GitHub files sit at the top of the repository, in `.github/`.

| Path | What it is |
|---|---|
| `index.html` | The app |
| `js/local.js` | Storage, backups, screenshots, AI, research and updates |
| `config.js` | Repository, folder, optional support link and optional Open in Claude link |
| `data/hub-data.js` | Core data: leagues, classes, and the list of league packs |
| `data/leagues/*.js` | One pack per league: builds, ladder, supports. Loaded when that league is opened |
| `data/demo.js` | The demo profile shown on first open |
| `tools/build_data.py` | Builds the data files |
| `tools/check_data.py` | Checks the data before you publish it; GitHub runs it on every push |
| `fonts/` | Bundled fonts (SIL Open Font License, see `fonts/OFL.txt`) |
| `manifest.json`, `sw.js`, `icons/` | Home-screen install and offline use |
| `version.json` | Latest app and data versions, read by the update check |
| `art/` | Class and ascendancy art (see [art/ARTWORK.md](art/ARTWORK.md)) |
| `hub-notes.md` | Version history, decisions and workflows |
| `../.github/workflows/pod2-check-data.yml` | Runs the data check on GitHub |
| `../.github/workflows/pod2-release.yml` | Makes the GitHub release and its zip for each new app version |
| `../.github/ISSUE_TEMPLATE/pod2-suggest-build.yml` | The Suggest a build form |

### Publish your own copy on GitHub

1. Create a public repository. Put the hub's files either at the top of it, or in a folder.
2. Open `config.js`, set `repo: 'your-name/your-repo'`, and set `dir` to the folder name (or `''` if the files sit at the top). Add `tipUrl` if you have a support page. If you share a copy of the hub inside Claude, put its claude.ai link in `claudeUrl`; Settings › AI then offers **Open in Claude**.
3. Copy the files from `.github/` to the top of the repository and fix the folder name in them (or remove it if the files sit at the top).
4. To get a web link: repository **Settings › Pages**, set **Source** to *Deploy from a branch*, pick `main` and `/ (root)`, and save. The link appears at the top of that page after a minute or two.

### Release new data

1. Update the data (Claude can produce it; see CLAUDE-SETUP.md). Set the new `version` in `data/hub-data.js`, in `YYYY.MM.DD` form (add `.1`, `.2` for a second release on the same day). Give each changed league pack the same version, both in its file and in the `packs` list.
2. Set `"data"` in `version.json` to the same version.
3. Run `python3 tools/check_data.py`. Fix anything it lists as an error.
4. Commit. Everyone's **Update data** button picks it up, and only changed packs download.

### Release a new app version

1. Bump `APP` in `js/local.js`, `"app"` in `version.json`, and `CACHE` in `sw.js` (so installed copies refresh).
2. Add a changelog line to `hub-notes.md`, and commit.
3. Commit to `main`. When `"app"` in `version.json` is new, the **Release** workflow zips this folder and publishes the GitHub release `pod2-v<version>` with it, for people who run it from a file.

## Credits

- Build data: [poe.ninja](https://poe.ninja) (play rates and supports), guides from [Maxroll](https://maxroll.gg/poe2) and [Mobalytics](https://mobalytics.gg/poe-2), video listings via [poebuilds.cc](https://poebuilds.cc), challenges from [poe2db](https://poe2db.tw). Each build links to its source.
- Class and ascendancy art: Grinding Gear Games. Castle header: AI-generated artwork. Map background, icons, app icon and weapon emblems: original to this project.
- Fonts: Cinzel, Alegreya and Alegreya Sans, under the SIL Open Font License (see [fonts/OFL.txt](fonts/OFL.txt)).

## License

The code is under the MIT License (see [LICENSE](LICENSE)). The fonts keep their own license. The art in `art/` and the castle header image are not covered by it; see [art/ARTWORK.md](art/ARTWORK.md). Path of Exile is a trademark of Grinding Gear Games.
