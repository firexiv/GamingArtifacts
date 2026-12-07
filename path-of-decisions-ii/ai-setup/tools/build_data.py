#!/usr/bin/env python3
"""Builds data/hub-data.js (core), data/leagues/<id>.js (one pack per league) and data/demo.js (demo profile).

Reference data: 1.0 league (Conquerors of Wraeclast, pre-launch), class and ascendancy info,
and the 0.5.5 Forbidden Rites demo league (builds, poe.ninja ladder snapshot, supports).
Run: python3 tools/build_data.py
"""
import json, os, re

def _find_app():
    """The app folder: the one holding data/hub-data.js. Works from ai-setup/tools in a copy of the
    project folder (../../app), from older flat copies, or with the folder given as the first argument."""
    import sys as _s
    if len(_s.argv) > 1 and os.path.isfile(os.path.join(_s.argv[1], 'data', 'hub-data.js')):
        return os.path.abspath(_s.argv[1])
    d = os.path.dirname(os.path.abspath(__file__))
    for _ in range(5):
        for c in (os.path.join(d, 'app'), d):
            if os.path.isfile(os.path.join(c, 'data', 'hub-data.js')):
                return c
        d = os.path.dirname(d)
    _s.exit('Could not find the app folder (the one with data/hub-data.js). Give its path: python3 check_data.py path/to/app')


ROOT = _find_app()
DATA_VERSION = "2026.12.06.2"
DATA_AT = "2026-12-06"
FR = "forbiddenrites"

# ---------------------------------------------------------------- classes
def asc(id, name, summary, nodes=(), status="", wiki=None, **kw):
    d = {"id": id, "name": name, "status": status, "summary": summary, "keyNodes": list(nodes),
         "wiki": "https://www.poe2wiki.net/wiki/" + name.replace(" ", "_") if wiki is None else wiki}
    d.update(kw)
    return d

WIKI_SRC = [{"name": "poe2wiki", "url": "https://www.poe2wiki.net/wiki/Ascendancy_class"}]
LATER_SRC = [{"name": "PoE Vault", "url": "https://www.poe-vault.com/poe2/news/path-of-exile-2-1-0-ships-with-10-classes-not-12-what-ggg-said-about-templar-marauder-and-the-missing-ascendancies"}]

def cls(name, order, identity, attrs, weapons, ascs):
    return {"name": name, "order": order, "identity": identity, "attrs": attrs, "weapons": weapons,
            "ascendancies": ascs, "patch": "1.0 pre-launch", "checkedAt": "2026-12-04", "src": WIKI_SRC}

classes = {
 "warrior": cls("Warrior", 1, "Maces, slams, warcries and shields.", ["Str"], ["Maces", "Shields"], [
   asc("titan", "Titan", "Slam specialist. Ancestral boosts and aftershocks on slams, heavy stuns, and a lot of life and armour. Colossal Capacity adds inventory space and unlocks Hulking Form.", ["Ancestral Empowerment", "Crushing Impacts", "Colossal Capacity", "Hulking Form"]),
   asc("warbringer", "Warbringer", "Warcry and totem specialist. Most nodes reward warcries, ancestral help and breaking enemy defences.", ["Answered Call", "Warcaller's Bellow", "Imploding Impacts", "Anvil's Weight"]),
   asc("smith-of-kitava", "Smith of Kitava", "Fire-forged warrior. Gets more out of gear, body armour especially, and uses fire for offence and defence.", ["Smith's Masterwork", "Living Weapon", "Against the Anvil", "Forged in Flame"])]),
 "sorceress": cls("Sorceress", 2, "Elemental spells: lightning, cold and fire.", ["Int"], ["Staves", "Wands"], [
   asc("stormweaver", "Stormweaver", "Storm and winter caster. Repeats spell hits, shapes lightning and cold, and keeps elemental infusions flowing.", ["Strike Twice", "Shaper of Storms", "Shaper of Winter", "Tempest Caller"]),
   asc("chronomancer", "Chronomancer", "Bends time. Cooldown resets, repeated casts and slowed enemies. Rewards timing over speed.", ["Now and Again", "Apex of the Moment", "Unbound Encore", "Ultimate Command"]),
   asc("disciple-of-varashta", "Disciple of Varashta", "Calls on three djinn through their baryas, each with its own branch of nodes.", ["Barya of Ruzhan", "Barya of Navira", "Barya of Kelari", "The Fourth Teaching"])]),
 "witch": cls("Witch", 3, "Minions, chaos and occult spells.", ["Int"], ["Wands", "Sceptres", "Staves"], [
   asc("infernalist", "Infernalist", "Fire and demons. Reworked for 1.0: announced additions include a demonic minion that can cast spells, up to three Infernal Hounds, and Covenant skills. New nodes not published yet.", status="reworked"),
   asc("blood-mage", "Blood Mage", "Pays for spells in life and turns crits into blood effects. Reworked for 1.0. New nodes not published yet.", status="reworked"),
   asc("lich", "Lich", "Energy shield caster built around a phylactery and chaos damage. Eternal Life and Soulless Form set the defensive style.", ["Eternal Life", "Soulless Form", "Crystalline Phylactery", "Necromantic Conduit"]),
   asc("abyssal-lich", "Abyssal Lich", "Hidden variant of the Lich, added in 0.3. A Lich who beats the Vessel of Kulemak at full strength can take it; three Lich notables are swapped for abyssal ones. Whether it stays in 1.0 is unconfirmed.", status="secret", wiki="",
       src=[{"name": "Vulkk", "url": "https://vulkk.com/2025/09/23/path-of-exile-2-abyssal-lich-witch-ascendancy-explained"},
            {"name": "PoE Vault", "url": "https://www.poe-vault.com/poe2/news/abyssal-lich-ascendancy-changes-how-you-play-your-witch"}])]),
 "ranger": cls("Ranger", 4, "Bows and ranged attacks.", ["Dex"], ["Bows"], [
   asc("deadeye", "Deadeye", "Projectile specialist. Range, marks and arrows that do not run out.", ["Far Shot", "Called Shots", "Endless Munitions", "Projectile Proximity Specialisation"]),
   asc("pathfinder", "Pathfinder", "Flasks and concoctions. Throws potions as skills and keeps its own flasks running.", ["Enduring Elixirs", "Brew Concoction", "Traveller's Wisdom", "Sustainable Practices"])]),
 "huntress": cls("Huntress", 5, "Spear and buckler. Throws the spear or fights up close.", ["Dex"], ["Spears", "Bucklers"], [
   asc("amazon", "Amazon", "Spear damage with brews, elemental surges and finishing blows on weakened targets.", ["Azmeri Brew", "Predatory Instinct", "In for the Kill", "Elemental Surge"]),
   asc("ritualist", "Ritualist", "Jewellery and blood rites. Unfurled Finger adds a ring slot; the rest feeds on corruption and sacrifice.", ["Unfurled Finger", "Mind Phylacteries", "As the Whispers Demand", "Corrupted Lifeforce"]),
   asc("spirit-walker", "Spirit Walker", "Wild spirits and companions. Calls spirit beasts and borrows their strength.", ["Primal Bounty", "Vivid Stampede", "Wild Protector", "The Natural Order"])]),
 "monk": cls("Monk", 6, "Quarterstaff or fists. Fast and evasive.", ["Dex", "Int"], ["Quarterstaves", "Unarmed"], [
   asc("invoker", "Invoker", "Elemental martial artist. Freezes, shocks and spreads ailments through spirit-driven strikes.", ["I am the Blizzard...", "I am the Thunder...", "Sunder my Enemies...", "Faith is a Choice"]),
   asc("acolyte-of-chayula", "Acolyte of Chayula", "Void and darkness. Reworked for 1.0. New nodes not published yet.", status="reworked"),
   asc("martial-artist", "Martial Artist", "Techniques for quarterstaff and fists, plus charge generation. Hollow Form lets many attacks work without a weapon.", ["Hollow Form Technique", "Hollow Focus Technique", "Way of the Stonefist", "Martial Master"])]),
 "mercenary": cls("Mercenary", 7, "Crossbows and grenades. Reloading is reworked in 1.0.", ["Str", "Dex"], ["Crossbows", "Grenades"], [
   asc("witchhunter", "Witchhunter", "Anti-caster hunter. Strong against energy shield, with solid defensive layers of its own.", ["Witchbane", "No Mercy", "Ceremonial Ablution", "Weapon Master"]),
   asc("gemling-legionnaire", "Gemling Legionnaire", "Gems implanted in the body. More gem levels, quality and attribute flexibility than any other ascendancy.", ["Implanted Gems", "Integrated Efficiency", "Thaumaturgical Infusion", "Adaptive Capability"]),
   asc("tactician", "Tactician", "Battlefield control. Cover, suppressing fire and artillery on call.", ["Unleash Hell!", "Suppressing Fire", "A Solid Plan", "Cannons, Ready!"])]),
 "druid": cls("Druid", 8, "Talismans and shapeshifting.", ["Str", "Int"], ["Talismans", "Staves"], [
   asc("oracle", "Oracle", "Fate and foresight. Nodes bend outcomes and open unusual paths on the tree.", ["Fateful Vision", "The Unseen Path", "Converging Paths", "Harmony Within"]),
   asc("shaman", "Shaman", "Elemental druid. Rage, natural disasters and an avatar that keeps evolving.", ["Avatar of Evolution", "Furious Wellspring", "Bringer of the Apocalypse", "Druidic Champion"])]),
 "duelist": cls("Duelist", 9, "Swords and stances. New in 1.0.", ["Str", "Dex"], ["Swords", "Shields"], [
   asc("knight", "Knight", "Banner-bearing warrior. Banner skills, a mounted charge, and Glory turned into Valour. Node details unconfirmed until the 1.0 notes.", ["Bannerlord", "Liberator's Chariot", "Honourbound"], status="new"),
   asc("master-at-arms", "Master-at-Arms", "Second Duelist ascendancy. GGG's own pages disagree on whether it arrives at launch. Nodes not revealed.", status="new")]),
 "shadow": cls("Shadow", 10, "Daggers, traps and Stealth. New in 1.0.", ["Dex", "Int"], ["Daggers", "Traps"], [
   asc("assassin", "Assassin", "Returns from the first game. Coverage points to burst damage from Stealth. Nodes not revealed.", status="new"),
   asc("infiltrator", "Infiltrator", "New ascendancy. Nothing confirmed before launch beyond the name.", status="new")]),
 "marauder": {"name": "Marauder", "identity": "Not in 1.0. No date announced.", "attrs": [], "weapons": [], "ascendancies": [],
              "status": "later", "patch": "after 1.0", "checkedAt": "2026-12-05", "src": LATER_SRC},
 "templar": {"name": "Templar", "identity": "Not in 1.0. No date announced.", "attrs": [], "weapons": [], "ascendancies": [],
             "status": "later", "patch": "after 1.0", "checkedAt": "2026-12-05", "src": LATER_SRC},
}
ASC = {a["id"]: (cid, a["name"]) for cid, c in classes.items() for a in c["ascendancies"]}

# ---------------------------------------------------------------- leagues
PIN_FR = [("arbiter-of-ash", "The Arbiter of Ash", "Fortress · Burning Monolith"),
          ("arbiter-of-divinity", "The Arbiter of Divinity", "Fortress · Origins of Divinity"),
          ("atziri", "Atziri, the Red Queen", "Vaal Temple"), ("xesht", "Xesht, We That Are One", "Breach"),
          ("aberration", "The Aberration", "Expedition"), ("bodach", "The Bodach", "Ritual"),
          ("tangmazu", "Tangmazu", "Delirium"), ("vessel-of-kulemak", "Vessel of Kulemak", "Abyss")]
CH_FR = [("riteseeker", "The Riteseeker", "Banish all 11 campaign Rites"), ("hunter", "The Hunter", "Kill 15 of the 20 named campaign rares"),
         ("ascendant", "The Ascendant", "All 8 ascendancy points"), ("master", "The Master", "Reach level 90"),
         ("reliquarian", "The Reliquarian", "50 uniques from Rituals"), ("nameless", "The Nameless", "Use 18 of the 24 Ritual omens"),
         ("cartographer", "The Cartographer", "Fill the Ritual, Delirium and Abyss atlas trees"),
         ("vanquisher", "The Vanquisher", "Kill The Aberration, Xesht and Atziri")]
pin = lambda t: [{"id": i, "name": n, "where": w} for i, n, w in t]
CASTLE = {"a": "hdr-1584.webp", "s": "hdr-800.webp", "pos": "68% 24%", "credit": "AI-generated artwork"}
leagues = {
 "conquerors": {"name": "Conquerors of Wraeclast", "patch": "1.0", "ninja": "", "order": 6, "status": "upcoming", "start": "2026-12-11",
   "banner": CASTLE,
   "progress": {"at": "2026-12-06", "challenges": [], "rewards": [],
     "pinnacles": pin([("arbiter-of-ash", "The Arbiter of Ash", "Fortress · Burning Monolith"),
                       ("vampire", "Vampire Boss [Placeholder]", "League vampire storyline")]),
     "note": "Placeholder until the 1.0 patch notes. Pinnacles from 0.5 onward carry over; their 1.0 locations are unconfirmed. The vampire entry stands in for the league's vampire storyline.",
     "src": [{"name": "Timesaver (0.5 Arbiter of Ash)", "url": "https://timesaver.gg/blog/poe2-arbiter-of-ash-guide"},
             {"name": "PoE Vault (1.0 vampire storyline)", "url": "https://www.poe-vault.com/poe2/news/path-of-exile-2-1-0-finishes-the-campaign-and-lets-players-siege-100-castles"}]}},
 FR: {"name": "Forbidden Rites", "patch": "0.5.5", "ninja": "forbiddenrites", "order": 5, "status": "ended", "demo": True,
   "progress": {"at": "2026-12-06", "pinnacles": pin(PIN_FR),
     "challenges": [{"id": i, "name": n, "req": r} for i, n, r in CH_FR],
     "rewards": [{"n": 2, "text": "Locust Footprints"}, {"n": 4, "text": "Locust Swarm finisher"}, {"n": 6, "text": "Wildwood Guardian pet"}, {"n": 8, "text": "Wildwood Affliction level-up effect"}],
     "note": "Demo data from 0.5.5. Challenges from poe2db. Pinnacles: the three named by the league's Vanquisher challenge (poe2db), the four Mobalytics lists for 0.5, and The Arbiter of Ash.",
     "src": [{"name": "poe2db", "url": "https://poe2db.tw/us/Forbidden_Rites_challenges"},
             {"name": "Mobalytics 0.5 challenges", "url": "https://mobalytics.gg/poe-2/guides/0-5-challenges"},
             {"name": "Mobalytics 0.5 notes", "url": "https://mobalytics.gg/poe-2/guides/0-5-patch-notes"}]}},
}

# ---------------------------------------------------------------- ladder (poe.ninja end-of-league snapshot)
TOTAL = 124075
ASC_COUNTS = [("gemling-legionnaire", 38897), ("martial-artist", 13440), ("disciple-of-varashta", 9061), ("oracle", 9049),
  ("spirit-walker", 8517), ("deadeye", 7612), ("infernalist", 7030), ("stormweaver", 4281), ("titan", 3570), ("blood-mage", 3341),
  ("acolyte-of-chayula", 2114), ("ritualist", 1992), ("lich", 1958), ("shaman", 1889), ("witchhunter", 1867), ("pathfinder", 1646),
  ("chronomancer", 1596), ("tactician", 1487), ("smith-of-kitava", 1318), ("abyssal-lich", 1190), ("warbringer", 918),
  ("amazon", 803), ("invoker", 439)]
SHARE = {a: round(c / TOTAL * 100, 1) for a, c in ASC_COUNTS}
def pairs(s):
    out = []
    for p in s.split(";"):
        n, v = p.rsplit("|", 1)
        out.append({"name": n.strip(), "share": float(v) if "." in v else int(v)})
    return out
ASC_SKILLS = {
 "abyssal-lich": "Entangle|44;Thunderstorm|40;Thrashing Vines|39;Bonestorm|37;Sigil of Power|32;Twister|25;Whirling Slash|24;Barrage|23",
 "acolyte-of-chayula": "Archon of Chayula|55;Poisonburst Arrow|32;Toxic Growth|30;Despair|23;Vine Arrow|21;Dark Consequences|10;Gas Arrow|10;Spearfield|8",
 "amazon": "Lightning Spear|27;Barrage|25;Ice Shot|21;Storm Lance|19;Sniper's Mark|19;Freezing Mark|18;Tornado Shot|18;Explosive Spear|16",
 "blood-mage": "Sigil of Power|35;Spark|33;Dark Consequences|29;Elemental Weakness|29;Comet|29;Doom Blast|25;Orb of Storms|21;Despair|16",
 "chronomancer": "Frost Bomb|54;Comet|52;Frost Wall|48;Elemental Weakness|41;Ice Nova|41;Sigil of Power|36;Powered by Verisium|29;Time Freeze|21",
 "deadeye": "Ice Shot|85;Tornado Shot|78;Freezing Mark|70;Barrage|65;Snipe|63;Ice-Tipped Arrows|34;Called Shots|13;Bow Shot|13",
 "disciple-of-varashta": "Kelari's Brutality|86;Kelari, the Tainted Sands|86;Kelari's Deception|84;Navira's Embrace|62;Navira, the Last Mirage|62;Navira's Fracturing|56;Ice Nova|40",
 "gemling-legionnaire": "Whirling Slash|29;Barrage|26;Oil Grenade|25;Twister|24;Flameblast|23;Frost Bomb|23;Elemental Weakness|21;Frost Wall|20",
 "infernalist": "Comet|71;Spark|66;Powered by Verisium|41;Living Bomb|37;Frost Bomb|33;Arc|33;Ice Nova|26;Elemental Weakness|17",
 "invoker": "Charged Staff|42;Whirling Assault|33;Flicker Strike|29;Profane Ritual|28;Falling Thunder|25;Tempest Bell|23;Elemental Expression|18;Shattering Palm|18",
 "lich": "Contagion|38;Despair|36;Essence Drain|36;Dark Effigy|35;Sigil of Power|23;Pain Offering|20;Chaos Bolt|18;Dark Consequences|18",
 "martial-artist": "Rend|46;Charged Staff|37;Pounce|37;Devour|25;Tempest Bell|25;Whirling Assault|24;Shattering Palm|24;Killing Palm|23",
 "oracle": "Entangle|58;Grim Pillars|44;Mana Tempest|27;Spark|25;Elemental Weakness|23;Frost Bomb|22;Thunderstorm|20;Thrashing Vines|20",
 "pathfinder": "Ice Shot|49;Tornado Shot|44;Barrage|29;Freezing Mark|23;Bow Shot|20;Poisonburst Arrow|19;Toxic Growth|17;Gas Arrow|16",
 "ritualist": "Spark|23;Barrage|18;Frost Wall|12;Frostbolt|12;Twister|12;Whirling Slash|11;Comet|11;Ice Shot|8",
 "shaman": "Spark|29;Walking Calamity|23;Comet|20;Maul|20;Shockwave Totem|20;Rampage|18;Furious Slam|18;Pounce|13",
 "smith-of-kitava": "Infernal Cry|53;Shield Wall|50;Detonate Dead|35;Fortifying Cry|31;Resonating Shield|30;Mace Strike|23;Shield Charge|20;Raise Shield|16",
 "spirit-walker": "Sniper's Mark|27;Twister|26;Whirling Slash|25;Barrage|25;Vivid Stampede|24;Companion: Quadrilla|17;Pain Offering|16",
 "stormweaver": "Spark|88;Comet|85;Frost Bomb|82;Elemental Storm|52;Arc|50;Sigil of Power|41;Orb of Storms|38;Pinnacle of Power|37",
 "tactician": "Galvanic Shards|26;Wolf Pack|24;Herald of Thunder|24;Stormblast Bolts|23;Crossbow Shot|22;Skeletal Frost Mage|14;Skeletal Brute|11",
 "titan": "Infernal Cry|30;Earthshatter|23;Shield Wall|23;Mace Strike|21;Boneshatter|17;Resonating Shield|16;Leap Slam|15;His Scattering Calamity|14",
 "warbringer": "Ancestral Spirits|38;Cluster Grenade|31;Infernal Cry|29;Fortifying Cry|28;Voltaic Grenade|27;Shield Wall|25;Seismic Cry|18;Forge Hammer|17",
 "witchhunter": "Freezing Mark|39;Frostbolt|33;Frost Wall|32;Galvanic Shards|24;Infernal Cry|22;Explosive Grenade|21;Seismic Cry|20;Stormblast Bolts|19",
}
SKILLS = ("Frost Bomb|17;Barrage|16;Spark|15;Comet|14;Elemental Weakness|13;Whirling Slash|12;Wolf Pack|11;Arc|11;Twister|11;Frost Wall|10;"
 "Oil Grenade|8;Sigil of Power|8;Freezing Mark|8;Pounce|8;Powered by Verisium|8;Flameblast|8;Entangle|7;Mana Tempest|7;Ice Shot|7;Tornado Shot|7;Ice Nova|7;"
 "Kelari's Brutality|6;Kelari, the Tainted Sands|6;Ice-Tipped Arrows|6;Kelari's Deception|6;Living Bomb|6;Tornado|6;Rend|6;Grim Pillars|6;"
 "Sniper's Mark|5;Charged Staff|5;Crossbow Shot|5;Orb of Storms|5;Snipe|5;Refutation|5;Navira's Embrace|5;Navira, the Last Mirage|5;Infernal Cry|5;"
 "Frostbolt|4;Spear Stab|4;Despair|4;Navira's Fracturing|4;Pain Offering|4;Spear Throw|4;Contagion|4;Flame Wall|4;Falling Thunder|4;"
 "Explosive Grenade|3;Whirling Assault|3;Tempest Bell|3;Thunderstorm|3;Devour|3;Shockwave Totem|3;Mace Strike|3;Firestorm|3;Profane Ritual|3;"
 "Cluster Grenade|3;Shattering Palm|3;Dark Consequences|3;Pinnacle of Power|3;Seismic Cry|3;The Stars Answer|3;Killing Palm|3;Bow Shot|3;"
 "Quarterstaff Strike|2;Lightning Warp|2;Flash Grenade|2;Flicker Strike|2;Thrashing Vines|2;Hollow Resonance|2;Gas Grenade|2;Ruzhan's Brand|2;"
 "Ruzhan, the Blazing Sword|2;Snap|2;Ball Lightning|2;Elemental Storm|2;Shield Wall|2;Vivid Stampede|2;Ruzhan's Trap|2;Mantra of Destruction|2;"
 "Raise Shield|1;Ember Fusillade|1;Doom Blast|1;Punch|1;Galvanic Shards|1;Voltaic Mark|1;Lightning Bolt|1;Fortifying Cry|1;Bitter Dead|1;"
 "Essence Drain|1;Shred|1;Resonating Shield|1;Leap Slam|1;Earthshatter|1;Boneshatter|1;Dark Effigy|1;Fireball|1;Enfeeble|1;Bloodhound's Mark|1;"
 "Detonate Dead|1;Poisonburst Arrow|1;Lightning Spear|1;Sunder|1;Archon of Chayula|1;"
 "Ice Shards|0.9;Bonestorm|0.9;Ancestral Cry|0.9;Rite of Restoration|0.9;Bone Cage|0.9;Glacial Bolt|0.9;Toxic Growth|0.9;Unearth|0.9;Power Siphon|0.9;"
 "Fragmentation Rounds|0.8;Lightning Arrow|0.8;Called Shots|0.8;Oil Barrage|0.8;Cull The Weak|0.8;Maul|0.8;Spearfield|0.8;Walking Calamity|0.8;"
 "Ice Strike|0.8;Righteous Descent|0.8;Lunar Assault|0.8;Explosive Shot|0.8;Permafrost Bolts|0.7;Forge Hammer|0.7;Stormblast Bolts|0.7;Grenade|0.7;"
 "Lightning Rod|0.7;Temporal Chains|0.7;Shield Charge|0.7;Vulnerability|0.7;Volcanic Fissure|0.6;Vine Arrow|0.6;Explosive Spear|0.6;Lunar Blessing|0.6;"
 "Detonate Living|0.6;Rampage|0.6;Voltaic Grenade|0.5;Cross Slash|0.5;Escape Shot|0.5;His Scattering Calamity|0.5;Molten Crash|0.5;Frost Darts|0.5;"
 "Hammer of the Gods|0.5;Molten Shower|0.5;Furious Slam|0.5;Storm Lance|0.5;Glacial Lance|0.5;Gas Arrow|0.5")

def build_ladder():
    asc_rows = []
    for rank, (a, n) in enumerate(ASC_COUNTS, 1):
        cid, name = ASC[a]
        asc_rows.append({"id": a, "name": name, "classId": cid, "count": n, "share": SHARE[a], "rank": rank})
    by_cls = {}
    for r in asc_rows:
        by_cls.setdefault(r["classId"], []).append(r)
    cl = []
    for cid, rows in by_cls.items():
        n = sum(r["count"] for r in rows)
        top = max(rows, key=lambda r: r["count"])
        cl.append({"id": cid, "name": classes[cid]["name"], "count": n, "share": round(n / TOTAL * 100, 1),
                   "top": {"id": top["id"], "name": top["name"], "share": top["share"]}})
    cl.sort(key=lambda r: -r["count"])
    for i, r in enumerate(cl, 1):
        r["rank"] = i
    return {"league": FR, "name": "Forbidden Rites", "patch": "0.5.5", "at": "2026-12-04", "skillsAt": "2026-12-05", "total": TOTAL,
            "asc": asc_rows, "classes": cl, "skills": pairs(SKILLS),
            "ascSkills": {k: pairs(v) for k, v in ASC_SKILLS.items()},
            "method": "Ascendancy share is that ascendancy's characters over all characters listed. Class share sums its ascendancies. Skill share is the share of characters using a skill as a main skill; spirit skills (persistent buffs, heralds, reserved minions) are removed by matching poe.ninja's Spirit list for the same group. Skills listed at 0.5% and up.",
            "src": [{"name": "poe.ninja · Forbidden Rites builds", "url": "https://poe.ninja/poe2/builds/forbiddenrites", "label": "Softcore trade, end-of-league snapshot"}]}

# ---------------------------------------------------------------- supports (top 10 linked gems per skill)
SUP = [
 ("Arc", 13295, "Dominus' Grasp|56;Sione's Temper|53;Urgent Totems III|37;Zenith II|24;Execute III|23;Efficiency II|23;Boundless Energy II|20;Rakiata's Flow|19;Pinpoint Critical|16;Dialla's Desire|11"),
 ("Barrage", 19379, "Perpetual Charge|88;Heightened Charges|72;Cooldown Recovery II|64;Rapid Casting II|48;Uhtred's Constellation|48;Olroth's Conviction|39;Efficiency II|29;Prolonged Duration II|16;Second Wind III|10;Cooldown Recovery I|4"),
 ("Comet", 17761, "Spell Cascade|68;Efficiency II|57;Boundless Energy II|57;Energy Retention|24;Zenith II|23;Execute III|17;Pinpoint Critical|17;Rakiata's Flow|13;Vorana's Siege|12;Dialla's Desire|11"),
 ("Elemental Weakness", 16115, "Heightened Curse|86;Efficiency II|70;Magnified Area II|48;Cursed Ground|44;Focused Curse|32;Prolonged Duration II|22;Ritualistic Curse|19;Doedre's Undoing|9;Spell Cascade|7;Rapid Casting II|7"),
 ("Entangle", 9031, "Branching Fissures II|70;Rapid Casting II|51;Magnified Area II|36;Living Lightning II|32;Accelerated Growth II|28;Mórrigan's Insight|21;Branching Fissures I|17;Zenith II|17;Biting Frost I|16;Heft|15"),
 ("Flameblast", 9325, "Considered Casting|92;Searing Flame II|88;Concentrated Area|88;Burgeon II|69;Controlled Destruction|64;Ignite III|21;Deliberation|18;Scouring Flame|5;Dialla's Desire|5;Eternal Flame II|3"),
 ("Freezing Mark", 9826, "Charged Mark|86;Prolonged Duration II|81;Eternal Mark|80;Mark of Siphoning II|61;Efficiency II|13;Cooldown Recovery II|13;Cold Mastery|12;Mark for Death II|9;Mark of Siphoning|7;Mark for Death|7"),
 ("Frost Bomb", 20546, "Spell Echo|57;Potent Exposure|51;Short Fuse II|45;Cooldown Recovery II|43;Overabundance II|40;Spell Cascade|32;Efficiency II|24;Overabundance I|20;Magnified Area II|17;Harmonic Remnants II|16"),
 ("Frost Wall", 12601, "Glacier|70;Spell Cascade|50;Cold Mastery|31;Ahn's Citadel|28;Efficiency II|27;Kaom's Madness|25;Boundless Energy II|24;Cooldown Recovery II|18;Dialla's Desire|12;Magnified Area II|11"),
 ("Grim Pillars", 6833, "Urgent Totems III|68;Efficiency II|43;Rakiata's Flow|36;Cold Mastery|36;Vorana's Siege|29;Magnified Area II|25;Spell Cascade|17;Execute III|14;Astral Projection|13;Boundless Energy II|10"),
 ("Ice Nova", 8113, "Magnified Area II|52;Encroaching Ground|43;Boundless Energy II|38;Rapid Casting II|27;Astral Projection|24;Efficiency II|16;Knockback|13;Energy Retention|12;Zenith II|12;Considered Casting|9"),
 ("Ice Shot", 8926, "Elemental Armament II|93;Fork|67;Ice Bite II|63;Rapid Attacks II|60;Rakiata's Flow|48;Garukhan's Resolve|33;Cold Attunement|24;Freeze|14;Execute III|13;Projectile Acceleration III|11"),
 ("Ice-Tipped Arrows", 7724, "Elemental Armament II|64;Magnified Area II|55;Short Fuse I|41;Elemental Focus|33;Short Fuse II|32;Cooldown Recovery II|21;Longshot II|21;Elemental Armament III|21;Cold Attunement|13;Rapid Casting II|12"),
 ("Kelari, the Tainted Sands", 7838, "Muster|98;Bidding II|75;Kurgal's Leash|68;Heft|38;Hulking Minions|32;Bidding III|23;Frost Nexus|18;Magnified Area II|18;Vorana's Siege|18;Lightning Attunement|16"),
 ("Kelari's Brutality", 7838, "Muster|98;Bidding II|75;Kurgal's Leash|68;Heft|38;Hulking Minions|32;Bidding III|23;Frost Nexus|18;Magnified Area II|18;Vorana's Siege|18;Lightning Attunement|16"),
 ("Kelari's Deception", 7666, "Muster|99;Bidding II|76;Kurgal's Leash|69;Heft|38;Hulking Minions|32;Bidding III|23;Vorana's Siege|18;Frost Nexus|18;Magnified Area II|18;Lightning Attunement|15"),
 ("Living Bomb", 7509, "Efficiency II|46;Boundless Energy II|43;Spell Cascade|36;Overabundance II|16;Energy Retention|15;Zenith II|15;Arbiter's Ignition|15;Pinpoint Critical|11;Execute III|9;Harmonic Remnants II|8"),
 ("Mana Tempest", 8987, "Efficiency II|93;Lightning Mastery|77;Advancing Storm|56;Cooldown Recovery II|24;Rapid Casting II|23;Arcane Surge|21;Uhtred's Rite|18;Morgana's Tempest|16;Mobility|16;Armour Demolisher II|10"),
 ("Oil Grenade", 10008, "Encroaching Ground|79;Magnified Area II|76;Nova Projectiles I|76;Multishot II|75;Short Fuse II|74;Potent Exposure|20;Persistent Ground III|14;Prolonged Duration II|6;Ignite III|6;Projectile Acceleration II|4"),
 ("Pounce", 9820, "Cooldown Recovery II|52;Brutus' Brain|47;Rapid Attacks III|42;Mark for Death II|41;Charged Mark|21;Eternal Mark|21;Freezing Mark|19;Holy Descent|17;Prolonged Duration II|16;Mark of Siphoning II|15"),
 ("Powered by Verisium", 9483, "Efficiency II|64;Boundless Energy II|50;Cooldown Recovery II|34;Energy Retention|21;Rapid Casting II|18;Spell Cascade|17;Encroaching Ground|13;Magnified Area II|11;Uhtred's Constellation|10;Glacier|6"),
 ("Rend", 6834, "Prolonged Duration II|89;Perpetual Charge|61;Heightened Charges|55;Rapid Attacks III|54;Rage III|45;Rapid Attacks II|31;Hit and Run|24;Magnified Area II|15;Blazing Critical|15;Innervate|6"),
 ("Sigil of Power", 9969, "Magnified Area II|92;Prolonged Duration II|91;Cooldown Recovery II|75;Rapid Casting II|47;Efficiency II|20;Second Wind III|12;Uhtred's Rite|5;Rapid Casting III|5;Mobility|5;Second Wind II|4"),
 ("Sniper's Mark", 6651, "Eternal Mark|69;Charged Mark|63;Charge Profusion II|47;Cooldown Recovery II|35;Prolonged Duration II|32;Mark for Death II|27;Mark of Siphoning II|24;Efficiency II|23;Mark for Death|21;Second Wind III|7"),
 ("Spark", 19065, "Pierce III|49;Projectile Acceleration III|42;Vilenta's Propulsion|40;Pinpoint Critical|34;Efficiency II|34;Zenith II|32;Rakiata's Flow|32;Rapid Casting II|22;Execute III|21;Considered Casting|14"),
 ("Tornado", 7408, "Prolonged Duration II|77;Advancing Storm|65;Expand|51;Magnified Area II|51;Efficiency II|50;Boundless Energy II|49;Slow Potency|30;Mobility|13;Rapid Casting II|12;Morgana's Tempest|11"),
 ("Tornado Shot", 8282, "Overabundance II|93;Durability|85;Prolonged Duration II|72;Blind II|64;Concentrated Area|25;Rapid Attacks II|23;Efficiency II|17;Magnified Area II|10;Projectile Acceleration III|5;Elemental Armament II|4"),
 ("Twister", 13156, "Projectile Acceleration III|97;Rakiata's Flow|54;Elemental Armament II|53;Salvo|53;Garukhan's Resolve|36;Prolonged Duration II|32;Execute III|23;Pinpoint Critical|23;Deliberation|20;Retreat II|19"),
 ("Whirling Slash", 15425, "Rapid Attacks III|94;Rage III|70;Knockback|58;Rigwald's Ferocity|49;Blazing Critical|48;Magnified Area II|25;Heightened Accuracy II|19;Punch Through|18;Blind II|12;Culmination II|9"),
 ("Wolf Pack", 13749, "Romira's Requital|46;Amanamu's Tithe|42;Loyalty|41;Minion Instability|39;Muster|32;Feeding Frenzy II|29;Rapid Attacks II|29;Infernal Legion I|27;Essence Harvest|23;Rage III|20"),
]
def skill_slug(n):
    return re.sub(r"\s+", "-", re.sub(r"[^a-z0-9\s-]", "", n.lower())).strip("-")
supports = {}
for name, chars, sup in SUP:
    supports[FR + "--" + skill_slug(name)] = {"league": FR, "skill": name, "at": "2026-12-05", "chars": chars,
        "src": "https://poe.ninja/poe2/builds/forbiddenrites?skills=" + name.replace(" ", "+"), "sup": pairs(sup)}

# ---------------------------------------------------------------- builds
NOSKILL = {"Companions", "Demon Calamity Bear", "Minions", "Plant spells", "Infernal Legion minions", "Minion army",
           "Permafrost Bolt", "Supporting Fire", "Djinn minions", "Damage over time", "Leveling route", "Mjölner", "Oil Barrage"}
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
def dshort(d):
    y, m, dd = d.split("-")
    return f"{int(dd)} {MON[int(m) - 1]}"
def skill_share(a, skill):
    for x in ASC_SKILLS.get(a, "").split(";"):
        if x and x.rsplit("|", 1)[0] == skill:
            return int(x.rsplit("|", 1)[1])
    return None
def kviews(v):
    return f"{v / 1000:.1f}".rstrip("0").rstrip(".") + "k" if v < 100000 else f"{round(v / 1000)}k"

def lead(id, a, skill, name, creator, site, url, title, rank, pick, tags, **kw):
    cid, aname = ASC[a]
    d = {"kind": "lead", "league": FR, "patch": "0.5.5", "classId": cid, "ascId": a, "mainSkill": skill, "name": name,
         "creator": creator, "site": site, "source": "video" if site == "YouTube" else "guide", "url": url, "title": title,
         "pick": pick, "rank": rank, "tags": tags, "status": "current", "confidence": "high", "checkedAt": "2026-12-05",
         "example": False, "budget": "", "difficulty": ""}
    if skill in NOSKILL:
        d["ninjaSkill"] = ""
    d.update(kw)
    return id, d

builds = {}
MX = "https://maxroll.gg/poe2/build-guides/"
# id suffix, asc, skill, name, creator, published, rank, slug, title, tags
GUIDES_MX = [
 ("arc-stormweaver", "stormweaver", "Arc", "Arc Stormweaver", "havoc", "2026-09-04", 1, "arc-stormweaver-build-guide", "Arc Stormweaver Build Guide", "ls"),
 ("bleed-rake-amazon", "amazon", "Rake", "Bleed Rake Amazon", "goratha", "2026-09-02", 3, "bleed-rake-amazon-build-guide", "Bleed Rake Amazon Build Guide", "ls"),
 ("boneshatter-titan-leveling", "titan", "Boneshatter", "Boneshatter Titan", "cptngarbage", "2026-09-04", 2, "boneshatter-titan-leveling-guide", "Boneshatter Titan Build Guide", "ls"),
 ("cold-snap-frostbolt-stormweaver-leveling", "stormweaver", "Ice Nova", "Ice Nova Snap Stormweaver", "zen_m", "2026-09-03", 3, "cold-snap-frostbolt-stormweaver-leveling-guide", "Ice Nova Snap Stormweaver Build Guide", "ls"),
 ("cold-spark-pathfinder", "pathfinder", "Spark", "Cold Spark Pathfinder", "goratha", "2026-09-02", 2, "cold-spark-pathfinder-build-guide", "Cold Spark Pathfinder Build Guide", "ls"),
 ("companion-spirit-walker", "spirit-walker", "Companions", "Companion Spirit Walker", "zizaran", "2026-09-17", 2, "companion-spirit-walker-build-guide", "Companion Spirit Walker Build Guide", "ls,minions"),
 ("demon-calamity-bear-shaman", "shaman", "Demon Calamity Bear", "Demon Calamity Bear Shaman", "Palsteron", "2026-09-27", 2, "demon-calamity-bear-shaman-build-guide", "Demon Calamity Bear Shaman Build Guide", "ls"),
 ("disciple-of-varashta-minion", "disciple-of-varashta", "Minions", "Minion Disciple of Varashta", "helmbreaker", "2026-12-01", 3, "disciple-of-varashta-minion-build-guide", "Disciple of Varashta Minion Build Guide", "ls,minions"),
 ("disciple-of-varashta-plant", "disciple-of-varashta", "Plant spells", "Plant Disciple of Varashta", "goratha", "2026-09-02", 4, "disciple-of-varashta-plant-build-guide", "Disciple of Varashta Plant Build Guide", "ls"),
 ("entangle-oracle", "oracle", "Entangle", "Entangle Oracle", "velyna", "2026-09-02", 2, "entangle-oracle-build-guide", "Entangle Oracle Build Guide", "ls"),
 ("essence-drain-lich", "lich", "Essence Drain", "Essence Drain Lich", "havoc", "2026-09-04", 1, "essence-drain-lich-build-guide", "Essence Drain Lich Build Guide", "ls"),
 ("falling-thunder-martial-artist", "martial-artist", "Falling Thunder", "Falling Thunder Martial Artist", "milkybk", "2026-11-25", 2, "falling-thunder-martial-artist-build-guide", "Falling Thunder Martial Artist Build Guide", "ls"),
 ("flameblast-oil-grenade-gemling", "gemling-legionnaire", "Flameblast", "Flameblast Oil Grenade Gemling Legionnaire", "cptngarbage", "2026-09-09", 2, "flameblast-oil-grenade-gemling-build-guide", "Flameblast Oil Grenade Gemling Build Guide", "ls"),
 ("frostbolt-cast-on-crit-comet-disciple-of-varashta", "disciple-of-varashta", "Frostbolt", "Frostbolt CoC Comet Disciple of Varashta", "zen_m", "2026-09-03", 2, "frostbolt-cast-on-crit-comet-disciple-of-varashta-build-guide", "Frostbolt Cast on Crit Comet Disciple Of Varashta Build Guide", "ls"),
 ("frostbolt-cast-on-crit-comet-oracle", "oracle", "Frostbolt", "Frostbolt CoC Comet Oracle", "zen_m", "2026-09-03", 3, "frostbolt-cast-on-crit-comet-oracle", "Frostbolt Cast On Crit Comet Oracle Build Guide", "ls"),
 ("frostbolt-cast-on-crit-comet-stormweaver-endgame", "stormweaver", "Frostbolt", "Frostbolt CoC Comet Stormweaver", "zen_m", "2026-09-03", 2, "frostbolt-cast-on-crit-comet-stormweaver-endgame-build-guide", "Frostbolt Cast On Crit Comet Stormweaver Endgame Build Guide", ""),
 ("gemling-legionnaire-twister", "gemling-legionnaire", "Twister", "Twister Gemling Legionnaire", "goratha", "2026-11-04", 4, "gemling-legionnaire-twister-build-guide", "Gemling Legionnaire Twister Build Guide", "ls"),
 ("glacial-lance-deadeye", "deadeye", "Glacial Lance", "Glacial Lance Deadeye", "aer0", "2026-09-12", 3, "glacial-lance-deadeye", "Glacial Lance Deadeye Build Guide", "ls"),
 ("hollow-focus-storm-wave-martial-artist", "martial-artist", "Storm Wave", "Hollow Focus Storm Wave Martial Artist", "goratha", "2026-11-04", 3, "hollow-focus-storm-wave-martial-artist-build-guide", "Hollow Focus Storm Wave Martial Artist Build Guide", "ls"),
 ("ice-shot-amazon", "amazon", "Ice Shot", "Ice Shot Amazon", "aer0", "2026-09-02", 2, "ice-shot-amazon-build-guide", "Ice Shot Amazon Build Guide", "ls"),
 ("infernal-legion-acolyte-of-chayula", "acolyte-of-chayula", "Infernal Legion minions", "Infernal Legion Acolyte of Chayula", "shayd", "2026-12-04", 3, "infernal-legion-acolyte-of-chayula", "Infernal Legion Acolyte of Chayula", "ls,minions"),
 ("infernal-legion-lich", "lich", "Infernal Legion minions", "Infernal Legion Lich", "shayd", "2026-12-04", 3, "infernal-legion-lich-build-guide", "Infernal Legion Lich Build Guide", "ls,minions"),
 ("lightning-arrow-deadeye", "deadeye", "Lightning Arrow", "Lightning Arrow Deadeye", "Crouching_Tuna", "2026-09-01", 4, "lightning-arrow-deadeye", "Lightning Arrow Deadeye Build Guide", "ls"),
 ("lightning-spear-amazon", "amazon", "Lightning Spear", "Lightning Spear Amazon", "Crouching_Tuna", "2026-12-04", 1, "lightning-spear-amazon", "Lightning Spear Amazon Build Guide", "ls"),
 ("lunar-assault-werewolf-oracle", "oracle", "Lunar Assault", "Lunar Assault Werewolf Oracle", "zen_m", "2026-09-03", 4, "lunar-assault-werewolf-oracle-build-guide", "Lunar Assault Werewolf Oracle Build Guide", ""),
 ("minion-army-acolyte-of-chayula", "acolyte-of-chayula", "Minion army", "Minion Army Acolyte of Chayula", "helmbreaker", "2026-12-05", 2, "minion-army-acolyte-of-chayula-build-guide", "Minion Army Acolyte of Chayula Build Guide", "ls,minions"),
 ("minion-army-infernalist", "infernalist", "Minion army", "Minion Army Infernalist", "helmbreaker", "2026-12-01", 1, "minion-army-infernalist-build-guide", "Minion Army Infernalist Build Guide", "ls,minions"),
 ("minion-army-lich", "lich", "Minion army", "Minion Army Lich", "helmbreaker", "2026-12-01", 2, "minion-army-lich-build-guide", "Minion Army Lich Build Guide", "ls,minions"),
 ("minion-army-shaman", "shaman", "Minion army", "Minion Army Shaman", "helmbreaker", "2026-12-01", 3, "minion-army-shaman-build-guide", "Minion Army Shaman Build Guide", "ls,minions"),
 ("minion-army-spirit-walker", "spirit-walker", "Minion army", "Minion Army Spirit Walker", "helmbreaker", "2026-12-02", 3, "minion-army-spirit-walker-build-guide", "Minion Army Spirit Walker Build Guide", "ls,minions"),
 ("oil-grenade-witchhunter", "witchhunter", "Oil Grenade", "Oil Grenade Witchhunter", "Crouching_Tuna", "2026-09-01", 1, "oil-grenade-witchhunter-build-guide", "Oil Grenade Witchhunter Build Guide", "ls"),
 ("permafrost-bolt-witchhunter", "witchhunter", "Permafrost Bolt", "Permafrost Bolt Witchhunter", "aer0", "2026-09-02", 2, "permafrost-bolt-witchhunter-build-guide", "Permafrost Bolt Witchhunter Build Guide", "ls"),
 ("poisonburst-arrow-acolyte-of-chayula", "acolyte-of-chayula", "Poisonburst Arrow", "Poisonburst Arrow Acolyte of Chayula", "goratha", "2026-11-30", 1, "poisonburst-arrow-acolyte-of-chayula-build-guide", "Poisonburst Arrow Acolyte of Chayula", "ls"),
 ("poisonburst-arrow-pathfinder", "pathfinder", "Poisonburst Arrow", "Poisonburst Arrow Pathfinder", "Crouching_Tuna", "2026-09-08", 1, "poisonburst-arrow-pathfinder", "Poisonburst Arrow Pathfinder Build Guide", "ls"),
 ("shield-wall-titan-endgame", "titan", "Shield Wall", "Shield Wall Titan", "carn", "2026-09-02", 1, "shield-wall-titan-endgame-build-guide", "Shield Wall Titan Endgame Build Guide", ""),
 ("shield-wall-warbringer", "warbringer", "Shield Wall", "Shield Wall Warbringer", "carn", "2026-09-07", 1, "shield-wall-warbringer-build-guide", "Shield Wall Warbringer Build Guide", "ls"),
 ("skeletal-sniper-infernalist", "infernalist", "Skeletal Sniper", "Skeletal Sniper Infernalist", "helmbreaker", "2026-09-03", 2, "skeletal-sniper-infernalist-build-guide", "Skeletal Sniper Infernalist Build Guide", "ls"),
 ("spark-comet-gemling-legionnaire", "gemling-legionnaire", "Spark", "Spark Comet Gemling Legionnaire", "legi", "2026-09-04", 3, "spark-comet-gemling-legionnaire-build-guide", "Spark Comet Gemling Legionnaire Build Guide", ""),
 ("spiral-volley-poison-pathfinder", "pathfinder", "Spiral Volley", "Spiral Volley Poison Pathfinder", "Crouching_Tuna", "2026-09-01", 3, "spiral-volley-poison-pathfinder", "Spiral Volley Poison Pathfinder Build Guide", "ls"),
 ("spirit-walker-twisters", "spirit-walker", "Twister", "Twister Spirit Walker", "aer0", "2026-09-02", 1, "spirit-walker-twisters", "Spirit Walker Twisters Build Guide", "ls"),
 ("supporting-fire-tactician", "tactician", "Supporting Fire", "Supporting Fire Tactician", "shayd", "2026-12-04", 1, "supporting-fire-tactician-build-guide", "Supporting Fire Tactician Build Guide", "ls"),
 ("tempest-flurry-invoker-leveling", "invoker", "Ice Strike", "Ice Strike Invoker", "milkybk", "2026-09-04", 1, "tempest-flurry-invoker-leveling-guide", "Ice Strike Invoker Monk Build Guide", "ls"),
 ("twister-deadeye", "deadeye", "Twister", "Twister Deadeye", "legi", "2026-11-29", 2, "twister-deadeye-build-guide", "Twister Deadeye Build Guide", "ls"),
 ("walking-calamity-shaman", "shaman", "Walking Calamity", "Walking Calamity Shaman", "cptngarbage", "2026-09-04", 1, "walking-calamity-shaman-build-guide", "Walking Calamity Shaman Build Guide", "ls"),
]
TAGS = {"ls": "league start"}
def tags(t):
    return [TAGS.get(x, x) for x in t.split(",") if x]
def guide_rat(a, skill, site, creator, pub):
    s = skill_share(a, skill)
    aname = ASC[a][1]
    lead_s = (f"{skill} is a main skill for {s}% of {aname} players on the ladder ({SHARE[a]}% of all characters)."
              if s is not None else f"{aname} holds {SHARE[a]}% of the ladder; this route is outside its most-used main skills.")
    return f"{lead_s} {site} guide by {creator}, tagged 0.5.5, updated {dshort(pub)}."
for sid, a, skill, name, creator, pub, rank, slug_, title, t in GUIDES_MX:
    i, d = lead("fr-mx-" + sid, a, skill, name, creator, "Maxroll", MX + slug_, title, rank, "top", tags(t), published=pub,
                rationale=guide_rat(a, skill, "Maxroll", creator, pub))
    builds[i] = d
# Mobalytics and the two hand-read Maxroll guides
MOB = "https://mobalytics.gg/poe-2/builds/"
for i, a, skill, name, creator, site, url_, title, rank, pub, t, rat in [
 ("fr-grim-pillars-oracle", "oracle", "Grim Pillars", "Grim Pillars Spell Totem Oracle", "Palsteron", "Maxroll", MX + "grim-pillars-spell-totem-oracle-build-guide", "Grim Pillars Spell Totem Oracle Build Guide", 1, "2026-09-07", "ls",
  "Oracle is fourth on the ladder (7.3%). Grim Pillars is on 44% of ladder Oracles, Spell Totem on 45%."),
 ("fr-hollow-form-whirling-assault-ma", "martial-artist", "Whirling Assault", "Hollow Form Whirling Assault Martial Artist", "Manni", "Maxroll", MX + "hollow-form-whirling-assault-martial-artist-build-guide", "Hollow Form Whirling Assault Martial Artist Build Guide", 1, "2026-09-03", "ls,mapping",
  "Martial Artist is second on the ladder (10.8%). About half of ladder Martial Artists run Hollow Form; a quarter use Whirling Assault."),
 ("fr-ice-shot-deadeye", "deadeye", "Ice Shot", "Ice Shot Deadeye", "Fubgun", "Mobalytics", MOB + "ice-shot-deadeye", "PoE 2 0.5.5 Fubgun Ice Shot Deadeye", 1, "2026-09-12", "ls,mapping,bossing",
  "Deadeye holds 6.1% of the ladder, and 85% of them use Ice Shot. One button for mapping, Snipe for bosses. Updated for 0.5.5 on 12 Sep."),
 ("fr-naviras-fracturing-dov", "disciple-of-varashta", "Navira's Fracturing", "Navira's Fracturing Disciple of Varashta", "MisoxShiru", "Mobalytics", MOB + "naviras-fracturing-varashta-league-starter", "[0.5.5] Navira's Fracturing Varashta League Starter Guide w/Acts Walkthrough", 1, "2026-09-19", "ls,budget,tanky,minions",
  "Disciple of Varashta is third on the ladder (7.3%), and 56% of them use Navira's Fracturing. Pitched as cheap and tanky, with an acts walkthrough."),
 ("fr-twister-gemling", "gemling-legionnaire", "Twister", "Twister Gemling Legionnaire", "snoobae85", "Mobalytics", MOB + "twister-gemling-legionnaire", "PoE 2 [0.5.5] Twister Gemling Legionnaire", 1, "2026-11-24", "ls,mapping",
  "Gemling Legionnaire holds a third of the ladder (31.3%), and 24% of them run Twister. Refreshed 24 Nov."),
]:
    k, d = lead(i, a, skill, name, creator, site, url_, title, rank, "top", tags(t), published=pub, rationale=rat)
    builds[k] = d

# Videos: two per ascendancy (top pick, then a wildcard where one exists)
YT = "https://www.youtube.com/watch?v="
VIDEOS = [
 ("fr-yt-glacial-lance-ritualist", "ritualist", "Glacial Lance", "Glacial Lance Ritualist", "MisoxShiru", "Vaja6Sp_QR4", "[0.5.5] The Most Satisfying Build in PoE 2 is BACK | Glacial Lance Ritualist League Starter", 66300, "top", 1, "ls"),
 ("fr-yt-ancestral-totem-ritualist", "ritualist", "Ancestral Warrior Totem", "Ancestral Warrior Totem Ritualist", "Adventurest Gaming", "RmZiQvLTXrY", "How I Accidentally Created a New Way to Play Totems | Path of Exile 2", 36700, "wildcard", 1, ""),
 ("fr-yt-sunder-shaman", "shaman", "Sunder", "Sunder Totem Shaman", "POEGuy", "agFuVsVA3P0", "POE 2 Sunder Totem Shaman Build - 0.5.5 reminder - | TANKY, LAZY & All Content viable.", 43100, "top", 1, "tanky"),
 ("fr-yt-maelstrom-shaman", "shaman", "Skeletal Warrior", "Melting Maelstrom Shaman", "Troy Tesko", "GsLBMXy3tDk", "Melting Maelstrom Shaman | Path of Exile 2 | 0.5.5 Off-Meta Build Guide", 98300, "wildcard", 1, "minions"),
 ("fr-yt-shield-wall-warbringer", "warbringer", "Shield Wall", "Warcry Shield Wall Warbringer", "Spud the King", "PY5ZqIiLW0k", "I CRY - THEY BLOW UP... Nuclear WARCRYER Build POE 2", 139000, "top", 1, ""),
 ("fr-yt-ancestral-totem-warbringer", "warbringer", "Ancestral Warrior Totem", "Ancestral Warrior Totem Warbringer", "Spud the King", "BzswII8gXSg", "A RANDOM Build Somehow Became a SCREEN MELTER | POE 2", 165000, "wildcard", 1, ""),
 ("fr-yt-arc-totem-gemling", "gemling-legionnaire", "Arc", "Arc Totem Gemling Legionnaire", "Ky - Path of Exile", "t6HXjq8Wnsg", "Arc Totem Gemling Legionnaire Build Guide 0.5.5 - Path of Exile 2", 315557, "top", 1, "ls,mapping"),
 ("fr-yt-glacial-bolt-gemling", "gemling-legionnaire", "Glacial Bolt", "Glacial Bolt Gemling Legionnaire", "josiahyeet", "RQ60wImgRgA", "[0.5.5] Glacial Bolt Gemling - 1 Button All Content EZ - League Start to Endgame Build Guide PoE 2", 105000, "wildcard", 1, "ls"),
 ("fr-yt-lightning-arrow-deadeye", "deadeye", "Lightning Arrow", "Lightning Arrow Deadeye", "Phoenix", "YHK4t8zP5Pk", "Path of Exile 2 [0.5.5] Lightning Arrow Herald Stacker Build (All content!)", 34900, "top", 1, ""),
 ("fr-yt-apr-deadeye", "deadeye", "Armour Piercing Rounds", "Armour Piercing Rounds Deadeye", "Dr3adful", "CaxqBLVWg0U", "Without Breaking The Bank In PoE 2, Armour Piercing Rounds Clone Deadeye Edition", 30900, "wildcard", 1, "budget"),
 ("fr-yt-skeletal-sniper-lich", "lich", "Skeletal Sniper", "Skeletal Sniper Lich", "MinionCasualMaster", "u8dKAuFzwr8", "POE2 0.5.5 - All round solid and fun League Starter - LICH MINIONS", 6500, "top", 1, "ls,minions"),
 ("fr-yt-shred-lich", "lich", "Shred", "Werewolf Shred Lich", "Jazzarus", "sd-AKrN0KG4", "I Think I Found a Better Werewolf Than Oracle… | PoE 2 Lich Build Guide", 7800, "wildcard", 1, ""),
 ("fr-yt-grenade-oracle", "oracle", "Explosive Grenade", "Explosive Grenade Oracle", "Schwingy", "D9WCcHmyhHs", "I Turned the Oracle Into a Walking NUKE.", 354000, "top", 1, ""),
 ("fr-yt-bitter-dead-oracle", "oracle", "Bitter Dead", "Bitter Dead Oracle", "P4wnyhof", "2YqXW1uv9Xk", "Only 0.1% Play This Broken Bitter Dead Druid - PoE 2 Level 1 to Endgame Guide", 86700, "wildcard", 1, "ls"),
 ("fr-yt-dot-pathfinder", "pathfinder", "Damage over time", "DoT Stacking Pathfinder", "Spud the King", "P4SC66ptxV8", "I Turned Pathfinder into DOT STACKING MONSTER | POE 2", 103000, "top", 1, ""),
 ("fr-yt-bleeding-concoction-pathfinder", "pathfinder", "Bleeding Concoction", "Bleeding Concoction Pathfinder", "787prada", "5EGh5E_xYNU", "HOW I MADE THE WORST SKILL IN THE GAME VIABLE (BLEEDING CONCOCTION PATHFINDER BUILD BREAKDOWN)", 28200, "wildcard", 1, ""),
 ("fr-yt-twister-blood-mage", "blood-mage", "Twister", "Bleed Twister Blood Mage", "KamiOps", "tpQgjyWjEjg", "Building a Bleed Twister Blood Mage From Scratch | PoE 2 Leveling Guide", 49000, "top", 1, "ls"),
 ("fr-yt-lightning-spear-blood-mage", "blood-mage", "Lightning Spear", "Righteous Lightning Spear Blood Mage", "Master T", "YTSXUjZzFhM", "ONESHOT All Pinnacles - Righteous Lightning Spear Bloodmage - Full Build Guide Poe 2 0.5.5", 11287, "wildcard", 1, "bossing"),
 ("fr-yt-spark-infernalist", "infernalist", "Spark", "Spark Infernalist", "Phalanx", "439ocVnTueI", "[0.5.5] Level 1 TO MAPS Infernalist Spark League Start Comprehensive Guide | Path Of Exile 2", 65400, "top", 1, "ls,mapping"),
 ("fr-yt-spiral-volley-infernalist", "infernalist", "Spiral Volley", "Spiral Volley Infernalist", "787prada", "ZV36j_dWmL8", "THE SPIRAL VOLLEY LIGHTNING WARP INFERNALIST BUILD GUIDE (POE2 NERD BREAKDOWN)", 28400, "wildcard", 1, ""),
 ("fr-yt-raging-spirits-spirit-walker", "spirit-walker", "Raging Spirits", "Raging Spirits Spirit Walker", "Mattjestic Life", "2LqEzdYWXFY", "NEW #1 ENDGAME 0.5.5 Spirit Walker RAGE MONKEY Build! | FREE 'Mini Headhunter Buffs'", 28800, "top", 1, "minions"),
 ("fr-yt-freezing-shards-spirit-walker", "spirit-walker", "Freezing Shards", "Freezing Shards Spirit Walker", "Troy Tesko", "KO9F9h-SBKI", "Freezing Shards Spirit Walker | Path of Exile 2 | 0.5.5 Off-Meta Build Guide", 133000, "wildcard", 1, ""),
 ("fr-yt-spear-shield-titan", "titan", "Explosive Spear", "Spear and Shield Bleed Titan", "Lexd", "vQibmfLbKFE", "Spear & Shield Bleed Titan is a STRONG 0.5.5 Leagustarter | Path of Exile 2: The Forbidden Rites", 96300, "top", 1, "ls"),
 ("fr-yt-sunder-titan", "titan", "Sunder", "Low Life Sunder Titan", "cArn_", "WxPTOa4JyV0", "Path Of Exile 2 Decree Of Loyalty Low Life League Starter | The Forbidden Rites 0.5.5", 23600, "wildcard", 1, "ls"),
 ("fr-yt-whirling-assault-invoker", "invoker", "Whirling Assault", "Whirling Assault Invoker", "Rynze", "rPBT4aEHFzU", "PoE 2 - Monk Build 10x Divines Whirling Assault Herald Of Ice chain Explosions - 0.5.5 Invoker", 51600, "top", 1, ""),
 ("fr-yt-gathering-storm-invoker", "invoker", "Gathering Storm", "Gathering Storm Invoker", "Rynze", "hAUeWvr3HeU", "PoE 2 - Gathering Storm Monk Build - Herald of Ice & Thunder - INSANE Chain Explosions! - 0.5.5", 13900, "wildcard", 1, ""),
 ("fr-yt-cold-spark-stormweaver", "stormweaver", "Spark", "Cold Spark Stormweaver", "Byankuu", "Whry_2VPJrk", "PoE 2 Stormweaver Build - Cold Spark - Sorceress Build | 0.5.5 Path of Exile 2", 60700, "top", 1, ""),
 ("fr-yt-elemental-storm-stormweaver", "stormweaver", "Elemental Storm", "Elemental Storm Stormweaver", "Mathilification", "WHV2-siNJW0", "All The Orbs And They Frequently Touch, Stormweaver Solar/Storm Orb League Starter Went Well", 52100, "wildcard", 1, "ls"),
 ("fr-yt-ice-nova-chronomancer", "chronomancer", "Ice Nova", "Ice Nova Chronomancer", "Ky - Path of Exile", "xoD2Xm2lzco", "Ice Nova Chronomancer Build Guide 0.5.5 - Path of Exile 2", 139000, "top", 1, ""),
 ("fr-yt-frost-darts-chronomancer", "chronomancer", "Frost Darts", "Frost Darts / Ice Nova Chronomancer", "CricketJam", "awgpbbmQRio", "(PoE2 - 0.5.5) Frost Darts/Ice Nova Chronomancer - Endgame T16 Mapping & Pinnacle Bossing", 37223, "wildcard", 1, "mapping,bossing"),
 ("fr-yt-wolf-pack-amazon", "amazon", "Wolf Pack", "Wolf Pack Amazon", "Talkative Tri", "wKjL8FLnAcc", "SURPRISINGLY STRONG Path of Exile 2 League Starter Build - Wolf Amazon [PoE 2 0.5.5]", 23300, "top", 1, "ls"),
 ("fr-yt-grenade-amazon", "amazon", "Explosive Grenade", "Explosive Grenade Amazon", "jonno_poe", "ntyrv5O5yB0", "Zero to Hero Grenade Amazon | Path of Exile 2 0.5 5 Forbidden Rites", 4400, "top", 2, "ls"),
 ("fr-yt-frostbolt-witchhunter", "witchhunter", "Frostbolt", "Infinite Loop Frostbolt Witchhunter", "Lazy Exile", "fnRBkIZAW5Y", "[PoE 2] The 0-Button AFK Infinite Loop Immortal Witchhunter | 0.5.5 Forbidden Rites", 237000, "top", 1, "tanky"),
 ("fr-yt-culling-dragon-witchhunter", "witchhunter", "Oil Barrage", "Culling Dragon Witchhunter", "KallTorak", "Yz0thXVlaQ0", "405% Culling Strike Threshold, Instant Warping, Oil Barrage One Shots - Culling Dragon Full Guide", 15200, "wildcard", 1, ""),
 ("fr-yt-djinn-dov", "disciple-of-varashta", "Djinn minions", "Djinn Minion Disciple of Varashta (SSF)", "Blazeworks TV", "d2QbaO-sJ3o", "The Most Insane SSF League Starter | Varashta Complete Campaign Guide (PoE 2 0.5.5)", 435386, "top", 1, "ls,minions,ssf"),
 ("fr-yt-leveling-dov", "disciple-of-varashta", "Leveling route", "Fast Leveling Disciple of Varashta", "mas0ny1", "7M6JZjJ-9Qw", "[POE2 0.5.5] China's Fastest Varashta Leveling Translated | Disciple of Varashta League Start Guide", 47200, "wildcard", 1, "ls"),
 ("fr-yt-poison-bow-acolyte", "acolyte-of-chayula", "Poisonburst Arrow", "Poisonburst Arrow Acolyte of Chayula", "Goratha", "h5O8hy1BzGc", "Poison Bow Acolyte of Chayula 0.5.5 League Start - Chaos Tornadoes MELT Everything", 80600, "top", 1, "ls"),
 ("fr-yt-pounce-acolyte", "acolyte-of-chayula", "Pounce", "Pounce Acolyte of Chayula", "Oscrix", "12i7NhSeuY4", "[0.55] Chayula Dogs Guide", 18800, "wildcard", 1, ""),
 ("fr-yt-manifest-weapon-tactician", "tactician", "Manifest Weapon", "Manifest Weapon Tactician", "P4wnyhof", "JcTnJcvG4BI", "This Merc Build is Easy Mode in Path of Exile 2, Tactician Act 1 to Endgame!", 129000, "top", 1, "ls,minions"),
 ("fr-yt-volcano-tactician", "tactician", "Volcano", "Volcano Wand Tactician", "Schwingy", "-QWQ75NDuvY", "I Tried Making Path of Exile 2's Best Wand Actually Work", 59600, "wildcard", 1, ""),
 ("fr-yt-avatar-of-fire-smith", "smith-of-kitava", "Shield Wall", "Avatar of Fire Shield Wall Smith of Kitava", "Lexd", "0BMbcYr3v0Y", "My BEST Leaguestart EVER | 0.5.5 Avatar of Fire + Smith of Kitava Shield Wall Build | PoE 2", 85500, "top", 1, "ls"),
 ("fr-yt-whirling-assault-smith", "smith-of-kitava", "Whirling Assault", "Whirling Assault Smith of Kitava", "Sanavixx", "vEkTX_0mvDI", "SPIN 2 WIN ⚔️ Whirling Assault Smith of Kitava Build Guide/Update⚔️ PoE2 0.5.5", 42200, "wildcard", 1, ""),
 ("fr-yt-shockburst-abyssal-lich", "abyssal-lich", "Shockburst Rounds", "Shockburst Rounds Abyssal Lich", "KamiOps", "k-gRHKhsm2Y", "This Galvanic Lich Never Lets Her Minions Fight | POE2 Build Guide", 30400, "top", 1, "minions"),
 ("fr-yt-rend-abyssal-lich", "abyssal-lich", "Rend", "Rend Abyssal Lich", "TumblerYumbler", "qwsFnMU6h5k", "Why you should play melee on Lich in Path of Exile 2", 27300, "top", 2, ""),
 ("fr-yt-falling-thunder-ma", "martial-artist", "Falling Thunder", "Falling Thunder Martial Artist", "FGKorbyn21", "ZbYMq1liTVw", "PoE 2 - My Martial Artist 0.5.5 League Starter - Giga Bonk - Monk Build Guide - Path of Exile 2", 139000, "top", 1, "ls"),
 ("fr-yt-shield-wall-ma", "martial-artist", "Shield Wall", "Shield Wall Martial Artist", "Moxsy", "WNa6-I5vNK0", "The Strongest Build Everyone Missed! // Path of Exile 2 Shield Wall Martial Artist (Eathbender)", 153000, "wildcard", 1, ""),
]
def video_rat(a, skill, views, pick):
    aname = ASC[a][1]
    s = skill_share(a, skill)
    if pick == "wildcard":
        head = f"A less common route for {aname} ({SHARE[a]}% of the ladder)."
    elif s is not None:
        head = f"{skill} is a main skill for {s}% of {aname} players on the ladder."
    else:
        head = f"{aname} holds {SHARE[a]}% of the ladder."
    return f"{head} About {kviews(views)} views. Listed under 0.5.5 on poebuilds.cc."
for i, a, skill, name, creator, vid, title, views, pick, rank, t in VIDEOS:
    k, d = lead(i, a, skill, name, creator, "YouTube", YT + vid, title, rank, pick, tags(t), views=views, published="",
                rationale=video_rat(a, skill, views, pick), note="View counts are approximate.")
    builds[k] = d

# One full guide with stage-by-stage progression, to show how full builds look
def sk(gem, role, *sup):
    return {"gem": gem, "role": role, "supports": list(sup)}
KY = "https://mobalytics.gg/poe-2/builds/cold-caster-chronomancer-ky"
builds["chronomancer-ice-nova"] = {
 "kind": "full", "league": FR, "patch": "0.5.5", "ninjaLeague": FR, "classId": "sorceress", "ascId": "chronomancer",
 "mainSkill": "Ice Nova", "name": "Ky's Cold Caster Chronomancer", "source": "guide", "site": "Mobalytics", "creator": "Ky",
 "url": KY, "status": "current", "example": False, "checkedAt": "2026-12-04", "budget": "low", "difficulty": "medium",
 "tags": ["league start", "bossing", "mapping"], "ascOrder": [],
 "summary": "Opens Act 1 on a chaos spell combo, then commits to cold in Act 2. Cold-infused Ice Nova clears, Frost Bomb and Snap feed the infusions. From Act 3, Frost Wall plus Frost Bomb becomes the boss burst.",
 "playstyle": "Curse, mark, raise Frost Wall, blow it up with Frost Bomb. Ice Nova for everything else. Freezing is most of the offence and much of the defence.",
 "pros": ["Freezes nearly everything", "Large area clear", "Author cleared pinnacles on under 10 divines of gear"],
 "cons": ["Frost Wall misbehaves in a few boss fights"],
 "links": {"guides": [{"name": "Mobalytics · Ky", "url": KY}], "pob": "", "trees": [{"label": "Mobalytics · tree per variant", "url": KY}]},
 "stages": [
  {"id": "act1-2", "label": "Act 1–2", "levels": "", "passives": "", "asc": "", "tree": KY,
   "gear": ["Life and resistances on armour/ES hybrid bases", "Amulet: + levels to spell skills", "Weapon: + spell levels, spell or cold damage, spell crit"],
   "skills": [sk("Ice Nova", "main", "Considered Casting", "Magnified Area I", "Zenith I"), sk("Frost Darts", "main", "Considered Casting", "Rapid Casting I"),
              sk("Frost Bomb", "utility", "Overabundance I", "Spell Echo", "Short Fuse I"), sk("Snap", "utility", "Harmonic Remnants I", "Considered Casting"),
              sk("Elemental Weakness", "utility", "Heightened Curse", "Efficiency I"), sk("Mana Remnants", "buff", "Harmonic Remnants I")],
   "swap": "Act 1 runs Contagion, Essence Drain and Bonestorm. Switch to cold once Ice Nova, Frost Bomb and Frost Darts each have two supports.",
   "tip": "Your first spirit gem goes to Mana Remnants."},
  {"id": "act3-4", "label": "Act 3 to campaign end", "levels": "", "passives": "", "asc": "", "tree": KY, "gear": [],
   "skills": [sk("Ice Nova", "main", "Considered Casting", "Magnified Area I", "Zenith II", "Pinpoint Critical"),
              sk("Frost Wall", "main", "Spell Cascade", "Considered Casting", "Magnified Area II", "Cooldown Recovery I"),
              sk("Frost Bomb", "utility", "Overabundance I", "Spell Echo", "Cooldown Recovery I"), sk("Snap", "utility", "Harmonic Remnants II", "Considered Casting", "Magnified Area II"),
              sk("Elemental Weakness", "utility", "Heightened Curse", "Efficiency I"), sk("Freezing Mark", "utility", "Prolonged Duration I"),
              sk("Siphon Elements", "buff", "Harmonic Remnants II"), sk("Mana Remnants", "buff", "Harmonic Remnants II")],
   "swap": "Frost Wall and Siphon Elements join. Bosses: curse, mark, Frost Wall, then Frost Bomb to shatter it. Frost Darts is filler.",
   "tip": "Siphon Elements keeps the cold infusions coming."},
  {"id": "maps-early", "label": "Early maps", "levels": "", "passives": "", "asc": "", "tree": KY, "gear": [],
   "skills": [sk("Ice Nova", "main", "Considered Casting", "Magnified Area I", "Zenith II", "Runic Extraction", "Pinpoint Critical"),
              sk("Frost Wall", "main", "Spell Cascade", "Considered Casting", "Magnified Area II", "Cooldown Recovery I"),
              sk("Frost Bomb", "utility", "Overabundance I", "Spell Echo", "Cooldown Recovery II", "Considered Casting"),
              sk("Snap", "utility", "Harmonic Remnants II", "Considered Casting", "Magnified Area II"), sk("Elemental Weakness", "utility", "Heightened Curse", "Efficiency II"),
              sk("Freezing Mark", "utility", "Prolonged Duration I"), sk("Siphon Elements", "buff", "Harmonic Remnants II", "Clarity II"),
              sk("Blasphemy", "buff", "Temporal Chains", "Ritualistic Curse", "Slow Potency")],
   "swap": "Blasphemy with Temporal Chains goes on. Fifth supports start appearing.", "tip": ""},
  {"id": "endgame", "label": "Endgame", "levels": "", "passives": "", "asc": "", "tree": KY, "gear": [],
   "skills": [sk("Ice Nova", "main", "Magnified Area II", "Zenith II", "Considered Casting", "Runic Extraction", "Ice Bite II"),
              sk("Frost Wall", "main", "Considered Casting", "Magnified Area II", "Cold Mastery", "Spell Cascade", "Cooldown Recovery II"),
              sk("Cast on Elemental Ailment", "main", "Comet", "Spell Cascade", "Powered by Verisium", "Efficiency II", "Boundless Energy II"),
              sk("Frost Bomb", "utility", "Overabundance I", "Spell Echo", "Magnified Area II", "Cooldown Recovery II", "Short Fuse I"),
              sk("Elemental Weakness", "utility", "Heightened Curse", "Focused Curse", "Efficiency II", "Cursed Ground"),
              sk("Blasphemy", "buff", "Temporal Chains", "Slow Potency", "Ritualistic Curse", "Magnified Area II"),
              sk("Sigil of Power", "buff", "Uhtred's Rite", "Prolonged Duration II", "Cooldown Recovery II", "Magnified Area II"),
              sk("Siphon Elements", "buff", "Harmonic Remnants II", "Lightning Mastery"), sk("Mana Remnants", "buff", "Harmonic Remnants II", "Clarity I"),
              sk("Remnants of Kalguur", "buff", "Harmonic Remnants II", "Remnant Potency I"), sk("Charge Regulation", "buff")],
   "swap": "Cast on Elemental Ailment fires Comet off your freezes. Sigil of Power joins. The guide's third endgame step is shown.", "tip": ""}],
}

# ---------------------------------------------------------------- meta
ART = {"v": 2, "at": "2026-12-05", "credit": "Grinding Gear Games", "creditLong": "Grinding Gear Games, official art.", "classes": {}, "asc": {}}
ART_CLASSES = {"druid": ("druid", "50% 15%"), "duelist": ("duelist-v2", "55% 15%"), "huntress": ("huntress", "46% 32%"), "marauder": ("marauder", "50% 15%"),
  "mercenary": ("mercenary", "50% 10%"), "monk": ("monk", "50% 18%"), "ranger": ("ranger", "35% 22%"), "shadow": ("shadow-v2", "44% 42%"),
  "sorceress": ("sorceress-v2", "50% 16%"), "templar": ("templar", "50% 12%"), "warrior": ("warrior", "50% 18%"), "witch": ("witch-v2", "50% 30%")}
ART_ASC = {"abyssal-lich": ("abyssal-lich-v2", "50% 22%"), "acolyte-of-chayula": ("acolyte-of-chayula", "50% 45%"), "amazon": ("amazon", "50% 33%"),
  "assassin": ("assassin", "47% 28%"), "blood-mage": ("blood-mage", "55% 48%"), "chronomancer": ("chronomancer", "50% 35%"), "deadeye": ("deadeye", "50% 30%"),
  "disciple-of-varashta": ("disciple-of-varashta", "50% 40%"), "gemling-legionnaire": ("gemling-legionnaire", "50% 33%"), "infernalist": ("infernalist", "45% 35%"),
  "infiltrator": ("infiltrator", "50% 28%"), "invoker": ("invoker", "50% 22%"), "knight": ("knight", "45% 22%"), "lich": ("lich-v2", "50% 30%"),
  "martial-artist": ("martial-artist", "50% 35%"), "master-at-arms": ("master-at-arms", "40% 45%"), "oracle": ("oracle", "50% 38%"), "pathfinder": ("pathfinder", "48% 30%"),
  "ritualist": ("ritualist", "50% 25%"), "shaman": ("shaman-v2", "50% 20%"), "smith-of-kitava": ("smith-of-kitava", "45% 25%"), "spirit-walker": ("spirit-walker", "45% 40%"),
  "stormweaver": ("stormweaver", "50% 35%"), "tactician": ("tactician", "50% 30%"), "titan": ("titan", "50% 35%"), "warbringer": ("warbringer", "50% 30%"),
  "witchhunter": ("witchhunter", "50% 40%")}
for k, (f, pos) in ART_CLASSES.items():
    ART["classes"][k] = {"a": f"art/{f}-a.webp", "t": f"art/{f}-t.webp", "b": f"art/{f}-b.webp", "pos": pos}
for k, (f, pos) in ART_ASC.items():
    ART["asc"][k] = {"a": f"art/{f}-a.webp", "t": f"art/{f}-t.webp", "b": f"art/{f}-b.webp", "pos": pos}

meta = {
 "settings": {"defaultLeague": "conquerors", "league": "Conquerors of Wraeclast", "patch": "1.0.0", "patchDate": "2026-12-11", "prelaunch": True, "checkedAt": "2026-12-04"},
 "art": ART,
 "data": {"version": DATA_VERSION, "at": DATA_AT, "notes": "Header credit corrected. Builds and numbers are the same as 2026.12.06.1: 1.0 pre-launch classes and league, plus the 0.5.5 demo league."},
}

# Format 2: a small core (meta, leagues, classes) plus one pack per league (builds, ladder, supports),
# so the app loads only the leagues in use.
PACKS = {FR: {"builds": builds, "ladder": {FR: build_ladder()}, "supports": supports}}
HUB = {"format": 2, "version": DATA_VERSION, "at": DATA_AT,
       "collections": {"meta": meta, "leagues": leagues, "classes": classes},
       "packs": {lg: {"version": DATA_VERSION, "file": f"data/leagues/{lg}.js", "builds": len(p["builds"])} for lg, p in PACKS.items()}}

# ---------------------------------------------------------------- demo (sample profiles, random names)
def ch(id, owner, name, cid, a, build, status, phase, last, goals=(), notes=""):
    return id, {"owner": owner, "name": name, "classId": cid, "ascId": a, "buildId": build, "status": status, "phase": phase,
                "lg": FR, "league": "Forbiddenrites", "lastPlayed": last, "updatedAt": last, "notes": notes, "next": "",
                "stage": "", "stagesDone": [], "ascTaken": [],
                "goals": [{"id": f"{id}-g{i}", "t": t, "done": d, "at": last} for i, (t, d) in enumerate(goals, 1)]}
chars = dict([
 ch("demo-morrowgale", "ashwyn", "Morrowgale", "sorceress", "chronomancer", "chronomancer-ice-nova", "active", "endgame", "2026-12-05",
    [("Cap cold resistance", True), ("Finish the Atlas tree", False), ("Kill Xesht", False)], "Frost Wall into Frost Bomb for bosses. Watch the cooldowns."),
 ch("demo-quillon", "ashwyn", "Quillon", "huntress", "spirit-walker", "fr-mx-spirit-walker-twisters", "active", "endgame", "2026-12-04",
    [("Finish the Ritual atlas tree", False), ("Kill The Bodach", True)]),
 ch("demo-ironquill", "ashwyn", "Ironquill", "mercenary", "gemling-legionnaire", "fr-twister-gemling", "active", "leveling", "2026-12-03",
    [("Reach Act 4", False), ("Find a crossbow with + levels", False)]),
 ch("demo-bramblecant", "ashwyn", "Bramblecant", "druid", "oracle", "fr-grim-pillars-oracle", "parked", "leveling", "2026-11-28", (), "Parked until a better staff drops."),
 ch("demo-silt-harrow", "ashwyn", "Silt_Harrow", "ranger", "deadeye", "fr-ice-shot-deadeye", "retired", "endgame", "2026-11-20"),
])
for c in chars.values():
    c["league"] = "Forbidden Rites"
DEMO_AT = "2026-12-01T12:00:00Z"
DEMO = {
 "profiles": {"ashwyn": {"name": "Ashwyn", "icon": "raven", "color": "moss", "order": 1, "uid": "", "at": DEMO_AT}},
 "chars": chars,
 "people": {
  "ashwyn": {"nowPlaying": "demo-morrowgale", "shortlist": ["fr-mx-arc-stormweaver", "fr-yt-djinn-dov", "fr-mx-lightning-spear-amazon"],
             "votes": {"fr-mx-arc-stormweaver": "up", "fr-yt-djinn-dov": "up", "fr-mx-lightning-spear-amazon": "up", "fr-yt-shred-lich": "down"},
             "arch": {"fr-yt-shred-lich": {"name": "Werewolf Shred Lich", "url": YT + "sd-AKrN0KG4", "classId": "witch", "ascId": "lich", "league": FR,
                                           "source": "video", "site": "YouTube", "creator": "Jazzarus", "at": DEMO_AT, "restoredAt": ""}},
             "corder": ["demo-morrowgale", "demo-quillon", "demo-ironquill"],
             "manual": [{"id": "m-demo-comet-totem", "name": "Cold Comet totem idea", "classId": "druid", "ascId": "oracle", "url": "",
                         "note": "Try Frostbolt into Cast on Critical with totems once the Oracle is out of the campaign.", "at": DEMO_AT, "lg": FR}],
             "names": [{"n": "Hollowmere", "at": DEMO_AT, "used": ""}, {"n": "Vael_Strand", "at": DEMO_AT, "used": ""}, {"n": "Grimsong", "at": DEMO_AT, "used": ""}]},
 },
 "goals": {
  "demo-g1": {"owner": "ashwyn", "league": FR, "text": "Get one character to level 90", "done": False, "at": DEMO_AT, "doneAt": ""},
  "demo-g2": {"owner": "ashwyn", "league": FR, "text": "Finish 4 challenges", "done": True, "at": DEMO_AT, "doneAt": "2026-12-03"},
  "demo-g3": {"owner": "ashwyn", "league": FR, "text": "Try a minion build", "done": False, "at": DEMO_AT, "doneAt": ""},
 },
 "journal": {
  "demo-j1": {"owner": "ashwyn", "at": "2026-12-04T20:10:00Z", "charId": "demo-morrowgale", "text": "Moved Morrowgale to Frost Wall for bosses. Much safer than face-tanking."},
  "demo-j2": {"owner": "ashwyn", "at": "2026-12-03T18:40:00Z", "charId": "demo-quillon", "text": "Quillon reached maps. Twister clears fine; single target is slow."},
  "demo-j3": {"owner": "ashwyn", "at": "2026-12-02T09:15:00Z", "charId": "", "text": "Guide I'm following: " + KY},
 },
 "progress": {
  f"{FR}-ashwyn": {"league": FR, "owner": "ashwyn", "at": DEMO_AT, "done": {k: "2026-12-03" for k in
     ["c-riteseeker", "c-hunter", "c-ascendant", "c-master", "p-arbiter-of-ash", "p-bodach", "p-xesht"]}},
 },
}

def check():
    for c in DEMO["chars"].values():
        assert c["buildId"] in builds, c["buildId"]
    for p in DEMO["people"].values():
        for b in p["shortlist"]:
            assert b in builds, b
    for b in builds.values():
        assert b["ascId"] in ASC, b["ascId"]

def dump(name, var, obj):
    js = json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    with open(os.path.join(ROOT, "data", name), "w", encoding="utf-8") as f:
        f.write(f"window.{var}={js};\n")
    return len(js)

if __name__ == "__main__":
    check()
    n1 = dump("hub-data.js", "PD2_DATA", HUB)
    os.makedirs(os.path.join(ROOT, "data", "leagues"), exist_ok=True)
    for lg, pk in PACKS.items():
        js = json.dumps({"league": lg, "version": DATA_VERSION, "collections": pk}, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
        with open(os.path.join(ROOT, "data", "leagues", lg + ".js"), "w", encoding="utf-8") as f:
            f.write(f"window.PD2_PACK({js});\n")
        print(f"data/leagues/{lg}.js {len(js)} bytes, {len(pk['builds'])} builds")
    n2 = dump("demo.js", "PD2_DEMO", DEMO)
    print(f"hub-data.js {n1} bytes; demo.js {n2} bytes")
