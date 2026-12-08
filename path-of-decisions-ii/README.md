# Path of Decisions II

A Path of Exile 2 build planner and character tracker. Free and fan-made. Not affiliated with or endorsed by Grinding Gear Games.

**[Open it online](https://firexiv.github.io/GamingArtifacts/path-of-decisions-ii/app/)** · **[Download it](https://github.com/firexiv/GamingArtifacts/releases)**

## How to use it

1. **Online:** open the link above. Nothing to install.
   **On your computer:** open [Releases](https://github.com/firexiv/GamingArtifacts/releases), pick the newest **Path of Decisions II**, and download `Path-of-Decisions-II-v….html`. Double-click it to open. It's one file; nothing to unzip.
2. Look around the demo (it uses 0.5.5 data), then press **Start with 1.0** to set up your own profile. 1.0 builds and play rates arrive as an in-app update after the 1.0 launch.
3. **On your phone:** open it online, then choose **Add to Home Screen** in your browser's menu. It then opens like an app and works offline.

## Your data

Everything you enter stays in your browser. Nothing is uploaded. Clearing your browser data clears it too, so press **Backup** at the bottom of any screen now and then to save a copy. **Settings › Restore** brings it back, or onto another device.

## Your own AI (optional)

Connect Claude or another AI in **Settings › AI** and it writes character names and researches builds for you. Step-by-step help is in [ai-setup](ai-setup/README.md).

## How I made it

I'm not a developer. I built this with Claude, Anthropic's AI, over a few weeks: I described what I wanted, tried each version, and sent back what was wrong until it worked the way I play. Claude wrote the code. I made the calls on what it does and how it looks.

- **Open code.** Plain HTML, CSS and JavaScript in [app](app/). No build step, no server, no trackers. Read it before you run it if you like.
- **Sourced data.** Classes, ascendancies, builds and play rates come from poe.ninja, the PoE2 wiki and guide sites. Each one shows its source and the date it was checked. Builds link to their creators; no guide text is copied.
- **Art.** Class and ascendancy art is Grinding Gear Games'. The header painting is AI-generated. The map and icons are drawn in code.

## Support

Found a problem or a good build? [Tell us on GitHub](https://github.com/firexiv/GamingArtifacts/issues?q=is%3Aissue%20label%3Apath-of-decisions-ii). Like it? [Ko-fi](https://ko-fi.com/firexiv).

Code: MIT License ([app/LICENSE](app/LICENSE)). Class and ascendancy art: Grinding Gear Games ([app/art/ARTWORK.md](app/art/ARTWORK.md)). Path of Exile is a trademark of Grinding Gear Games.
