# Neon Odyssey: Classes, Subclasses & Spells (Foundry VTT module)

For Foundry VTT v14 with the dnd5e system 6.0.6 (2024 rules). Classes, subclasses, spells, species, backgrounds, origin feats, gear, rules, monsters and starships follow *Neon Odyssey Outrunner's Handbook v0.2.0*, *Cosmic Codex v0.2.0* and *Overdrive Expansion v0.2.0* (Playtest 2).

## Contents
- **Classes & Subclasses**: 13 classes and 52 subclasses (26 from the Handbook, 26 from Overdrive).
- **Class & Subclass Features**: all class features, subclass features and option lists (Esoteric Secrets, Psi Shaping, Hypertech Schematics, Primal Forms, Primal Aspects).
- **Species**: 21 species with all their traits (Size choice, speeds, Darkvision, skill choices, trait activities and uses). Laika and Saurian lineage tables are included in the Lineage trait.
- **Backgrounds & Origin feats**: the 24 Playtest 2 backgrounds (ability scores, skills, tools, Computers/Technology, vehicles, languages, Origin feat and starting equipment) plus the custom "Outrunner" background, and 43 Origin feats (14 homeworld feats and 29 new ones, including Mystic Initiate and Hypertech Initiate). Neon Odyssey languages are registered.
- **Spells**: 95 new Neon Odyssey spells (including Cosmic Smite).
- **Equipment**: 49 weapons, 5 armors, 10 weapon/armor modules, 21 tools, ammunition and 94 pieces of outrunning gear, priced in Galactic Notes ($).
- **Art**: class emblems and subclass portraits taken from the books.
- **Spell Lists**: one class spell list per spellcasting class, registered with dnd5e so the spell browser and preparation filters work.

## Automation
- Class level-up Advancements: Hit Points, saving throw and skill proficiency choices (including the new Computers and Technology skills), feature grants by level, subclass choice at level 3, ASI/Epic Boon, scale values, and option choices (Esoteric Secrets, Hypertech Schematics, Psi Shaping).
- Subclass feature grants by level. "X Spells" features grant always-prepared spells at the correct levels.
- Features that rename 2024 PHB features (for example Surge = Rage, Invigorate = Lay on Hands, Cheap Shot = Sneak Attack) reuse the official dnd5e automation (uses, activities, effects, scale values) with Neon Odyssey text.
- New features and spells get Activities generated from their text: uses and recovery, activation, attack, save (DC and ability), damage, healing and temp HP, and higher-level scaling.
- Weapons: attack activities, Powered attacks (they use one of the 25 charges in the Power Cell, plus a Replace Power Cell action), Reload magazine tracking with a Reload action, Burst and Scatter saves (DC 15), Thrown attacks, mastery and ranges. Neon properties (Powered, Burst, Braced, Close Quarters, Reload, Scatter, Pummel) are registered as weapon properties.
- Tools have check activities with the Utilize DCs. Consumables (Acid Vial, Healing Stim, Toxin, etc.) have save, heal or damage activities and are used up when spent.
- Cryptist Occult Magic uses its own slot table (3 slots at level 7, 4 at 13, 5 at 19), applied by `scripts/neon-odyssey.mjs`.

## Character sheet export
On a character sheet, open the ⋮ menu and click **Export Character Sheet (PDF)** to download the official Neon Odyssey form-fillable sheet filled with the character (abilities, skills, HP, attacks, features, proficiencies, equipment, spell slots and prepared spells). Extra pages at the end list every species trait, class and subclass feature, feat and prepared spell with its full description. Uses [pdf-lib](https://github.com/Hopding/pdf-lib) (MIT, `lib/pdf-lib-LICENSE.md`).

## Neon Odyssey DM campaign import
In the Neon Odyssey DM app, use **Export campaign** to save a `.json` file. In Foundry (GM only), open the Journal tab and click **Import from Neon Odyssey DM**, then pick that file. Wiki entries become Journal Entries (sorted into type folders, `[[links]]` become working links), saved NPCs become NPC actors with their species, maps become Scenes with pins as map notes, and sessions become pages in a Sessions journal. Importing the same campaign again updates the existing documents instead of duplicating them. Scripts can call `game.modules.get("neon-odyssey").api.importDmCampaign(data)`.

## GM tools: encounters, loot and shops
- **Encounter Builder** (skull button on the left toolbar, GM only): set party size, average level and difficulty (Low, Moderate or High, using the 2024 DMG XP budgets), pick a creature type and which monster compendiums to use (Neon Odyssey Bestiary, dnd5e Monsters (SRD), dnd5e Actors and any other installed monster compendium), then click **Generate** or add monsters by name. **Place on Scene** imports them into a "Neon Encounters" folder, drops their tokens at the centre of the view (hidden if you want) and adds them to combat. Scripts: `api.encounterBuilder()`, `api.generateEncounter(pool, options)`.
- **Loot Generator** (money-sack button on the left toolbar, GM only): rolls Galactic Notes for a Challenge Rating band and creature count, plus random Neon items of matching value, posts them to chat and can give them straight to a character. Scripts: `api.rollLoot(options)`.
- **Shop Generator** (shop button on the left toolbar, GM only): creates a journal in "Neon Shops" with random stock, prices (with an optional % change) and quantities for a General Store, Weapon Shop, Armor & Modules, Tools & Instruments, Pharmacy & Explosives or Black Market. Players drag items from it onto their sheet. Scripts: `api.generateShop(options)`.
- **Loot & Shop Tables** compendium: roll tables for loot by value, shop stock by category and credits by Challenge Rating, for rolling by hand.

## Starship combat
Select a starship token and click the ship-wheel **Helm** button on its token HUD. The 8 Playtest 2 player ships (Interceptor, Striker, Bomber, Duelist, Sentinel, Demolisher, Space Runner, Star Freighter) are in the Vehicles folder and the 24 enemy ships are in the Enemy Starships folder. Use a hex grid: Fly Speed is in hexes, 1 hex = 500 ft in atmosphere or 1,500 ft in space. The Helm has Forward, Keep Course, Turn, Side Slip, Pivot, Drift, Loop and Dash, plus the stunts (Tight Turn, Wingover, Hard Loop, Pursuit, Ram, Skimming, Risky Docking; one per move, two with Dash). Ships with Power Dice get a **Power Dice** item with the 6 Power Die options; at the start of the ship's turn in combat it rolls to regain a die (mechs roll to vent Heat). The Superiority Fighter is from the older Pre-Launch rules.

**Testing ships:** the GM can click the rocket **Neon Starship Test Scene** button on the left toolbar (Token controls). It makes a hex scene with the Interceptor, Duelist, Bloodfleet Cutter and Cavalon Sword, and opens a checklist of Helm moves, stunts, combat turns, weapons, shields, Power Dice and mech Heat to try. Click it again to reset.

**Crew Stations:** click the **Crew Stations** button (people icon) on a vehicle's token HUD or in its sheet's ⋮ menu. Each station (Controls, weapon stations, Sensors, Operations…) has a drop-down to assign a character, and buttons for its weapons and systems (Helm, Hailing, Jam Comms, Malware Strike, Repair, Sensor Mode, Search, Scan, Focus/Reset Shields). The crew member at Controls is the pilot. A weapon fired from a station adds the PB of the crew member at that station. A used station is marked until the start of that crew member's next turn.

**Vehicle Exhaustion:** vehicles have no Exhaustion field in dnd5e, so the module tracks it (Mech Heat overheating adds Ion Exhaustion) and shows a **Vehicle Exhaustion** effect: −2 per level to the vehicle's checks and saves, and −1 hex of Helm speed per level. The Engineering (or Controls) station has a **Remove Ion Exhaustion** button: the crew member makes a DC 15 Intelligence (Technology) check and removes 1 level, plus 1 per 5 over the DC.

**Random Space Encounter:** the GM can click the meteor **Neon Random Space Encounter** button on the left toolbar. It uses the Cosmic Codex point budget (Threat points per enemy ship, budget per player starfighter or transport and difficulty), picks enemy ships at random (optionally from one group, such as Bloodfleet or Cavalon), and places them with the party's ships on a new space scene or the current one, ready for combat. Enemy ships comparable to a player ship class also get an optional Power Dice item (GM option in the Cosmic Codex).

**Zero gravity:** give a creature the **Floating (Zero-G)** condition from the token HUD. Its weapon attacks get Disadvantage (melee only if it has no Swim or Fly Speed). **Mag Boots** have an Anchor / Release button that removes or restores Floating.

## Languages and invented scripts
The module has the 27 languages from the Outrunner's Handbook (p. 17), and each one has its own invented script, made as a normal font file in `fonts/` (for example **Neon Hadalic** uses wave and tentacle shapes, **Neon Pixlish** pixel blocks, **Neon SIGNAL** circuit traces). Each font maps the letters a–z (upper and lower case) and 0–9 to that script, so any text typed in the font shows in the language's script.

**In Foundry, with [Polyglot](https://foundryvtt.com/packages/polyglot):** install and enable Polyglot. The module sets every Neon language to its own script. Pick the language in the drop-down under the chat box before sending: characters who know it read the text, everyone else sees it in that language's script, and the GM sees both. In a journal, select text and pick the language under **Format → Polyglot** in the editor. The scripts are also in the journal editor's **Font** list, to write a whole passage in a script.

**Outside Foundry (LibreOffice, Word…):** download `neon-odyssey-language-fonts.zip` from the release, install the `.ttf` files (Windows: right-click → **Install for all users**; macOS: double-click → **Install Font**; Linux: copy to `~/.local/share/fonts`), restart LibreOffice, then choose a font such as **Neon Hadalic** and type. `Neon-Odyssey-Alphabets.pdf` in the zip shows every letter of every script. **Translator for players:** `neon-translator.html` in the zip (also in the module's `translator/` folder) opens in any browser, on a computer or phone, with no internet. Pick the language, then tap the symbols on a letter to read it, or paste text copied from the LibreOffice file or its PDF. It also shows a reply in the script. The fonts are rebuilt with `python3 tools/gen_fonts.py` (needs `fonttools` and `skia-pathops`).

## Character creator
Click **Neon Character Creator** in the Actors tab. It walks through name and ability scores (Standard Array, Point Buy or manual), species, background (with its Homeworld origin feat), class and starting level, then creates the character and opens dnd5e's advancement windows for the species, background and each class level, including the subclass at level 3. Tick **Include dnd5e 2024 content** to also offer the 2024 species, backgrounds and classes. Scripts: `api.characterCreator()`.

## Install
Unzip into `Data/modules/neon-odyssey` (or install the zip with a manifest host), then enable it in your world.

## Notes
- Some spells and features reference PHB-only spells. These link to the `dnd-players-handbook` module when the spell isn't in the SRD. Without that module, those grants show as missing.
- Generated automation covers the common cases. Complex features may still need manual adjustment.
- Rebuild the packs from YAML: `npm i && node build.mjs`.

## v0.4.0 additions

- **Starting equipment:** each class's A/B/C starting equipment choice grants the real Neon Odyssey items and Galactic Notes.
- **Bestiary & Summons** (Actor compendium):
  - 8 bestiary creatures (Chatterling, Harmonic Kindred, Jellikin, Mindclinger, Omnibot, Pixpal, Spy Drone, Starry Guide) with book art and tokens.
  - 14 summoned creatures (Autonomous Assistant, the 9 spell spirits, Rivet Turret, Ambush/Battle/Swift Form).
  - The Summon spells, Autonomous Assistant, Riveter's Deploy Turret and Primalist's Primal Channel have Summon activities that place the token.
  - 6 planetary vehicles as dnd5e vehicle actors with crew-station actions.
- **Rules journal:** Computers & Technology skills, Aether Exposure, Grid Spiking, equipment rules, Hypertech spellcasting and vehicle rules.
- **Automation:**
  - Laika and Saurian lineages are chosen when the species is added; their passive benefits apply through Active Effects.
  - Conditions named in a feature, spell or item (Prone, Restrained, Frightened…) are attached to its activity so they can be applied to targets.
  - Cryptist and Esper ask for Intelligence or Charisma when the class is added.
  - Packs (Outrunner's Pack etc.) add their contents to your inventory.

## Install

In Foundry: **Add-on Modules → Install Module**, paste this manifest URL:

```
https://github.com/psikiller89/neon-odyssey/releases/latest/download/module.json
```

## Rebuilding

`tools/` contains the Python generators that read the PDFs and write `packs/_source`; `node build.mjs` compiles the packs.

## v0.5.0 additions

- **Cosmic Codex monsters:** 47 stat blocks (Abyssal Snapper through Weird Scientist) as NPC actors with book art, in the "Cosmic Codex Monsters" folder of the Bestiary & Summons compendium. Marines and Psi Minds have no art in the book and use the default token.
- **Machinist – Hypertech Schematics:** chosen on level-up (3 at level 2, more per the table, one swap per later level), with level prerequisites enforced. Each schematic has an **Apply Schematic** enchant activity: drag your weapon/armor/gear onto the chat card to turn it into a hypertech item (Weapon/Shield/Armor Upgrade add their magic bonus; Armor Upgrade becomes +2 at Machinist 14).
- **Machinist – Spark of Innovation:** spells are now granted per Machinist level (5, 7, 9, 11, 13, 15) instead of all at once, each castable once per Long Rest without a slot.
- Fixed Active Effect format for Laika/Saurian lineage effects (Foundry v14).

## v0.5.1 fixes

- **Spells:** Gene Splicing (level 2 Transmutation) and Temporal Lifeline (level 4 Conjuration) were imported as cantrips with no school and missing from every class list; both now have the correct level, school and class lists.
- **Class scale values:** blank scale identifiers (Sneak Attack dice, Second Wind, Action Surge, Indomitable, Surge uses, Favored Enemy, Unarmored Movement, Wild Shape uses, Known Forms, Elemental Fury, cantrips known) are now explicit, so formulas such as `@scale.scoundrel.sneak-attack` resolve.
- **Renamed features:** resource links copied from the 2024 rules (e.g. Threat Suppression spending Cosmic Conduit, Disciple features spending Focus, Persistent Surge restoring Surge uses, Kinetic Impact damage) now point at the Neon Odyssey feature names.
- **Monsters:** attack damage whose type wrapped onto the next line in the books (Omnibot, Calamity Spawn, Murder Clown, Ice Stalker and others) is now included, and NPC attack damage uses the flat bonus from the stat block.
- Hitscan Enhancement no longer shows a stray attack button.

## v0.5.2 fixes

- **Shield of the Elements (Cryptist, Primeval):** adds a "Shield of the Elements" AC calculation (10 + Con + your spellcasting ability modifier while unarmored). Foundry uses whichever AC calculation is highest.
- **Archaic Element (Cryptist, Primeval):** spell and weapon damage rolls add your mastered damage types to the damage type list in the roll window, so you can switch the damage to them. Damage of a mastered type ignores the target's Resistance (dnd5e 6.1+ marks it on the damage card; older dnd5e applies it when you click Apply).
- **Area templates:** Nilari Breath Weapon has two buttons, 15-ft Cone and 30-ft Line (5 ft wide), each placing its area on the map, and its damage grows 1d10 → 4d10 at character levels 5, 11 and 17. Wyrmhole Slip places a 10-ft Difficult Terrain area that stays where you put it (starting or destination space). Yoggoth Hypnagogic Droning places its 20-ft Emanation and Arc Mage Ultimate Flare its 30-ft Cube (range 150 ft).
- **Exomech exosuit:** Bonded Exosuit has a **Create Exosuit** button: pick a suit of Heavy Armor and it becomes "<name> (Exosuit)" with +2 AC (Dynasteel Plating), Environment Seals and no Strength requirement. **Enter / Exit Exosuit** now toggles: entering makes you Large with Advantage on Strength checks and saves and puts the exosuit on (taking off other armor); exiting takes it off and puts your previous armor back on.
- **Disciple weapons:** Anomaly Glitch in the Hypergrid has **Hyper Arsenal** buttons that make a Simple Ranged weapon a Disciple weapon (Submachine Guns also gain Light), and Ghostframe Infiltration and Elimination has **Blade Master: Combat Sword**. Use the button and pick the weapon, as with Combat Tradition. A Disciple weapon keeps its normal Attack and gets an extra **Attack (Combat Tradition Die)** button, so you choose its own damage or the Combat Tradition die each attack. Anomaly Impossible No More now applies its Fly Speed and hover to you when used.
- **More area templates:** 53 more features, species traits, gear, spells and monster actions now place their area on the map when used, for example Starshine, Flamethrower, Steel Bearings, Grav Spikes, Gravitic Flux, Upbeat Aura, Solari Lightbringer's Glare, Raizo Unleash the Storm and monster grenades, cones and breath attacks. Passive auras, lights and object sizes are left without templates.
- **Explosives:** the Explosives item has one button per charge and grenade (Small and Large Breaching Charge, EMP, Flashbang, Frag, Incendiary, Smoke, Plasma), each placing its Sphere with a DC 15 save. Abyssal Breach grows to a 20-foot Sphere at Voidcaller level 6, the Rivet Turret has Enhanced Emplacements buttons, and the Lesser Discordant Spirit's Death Burst places its 10-foot Emanation.
- **Dirty Fighting (Enforcer, Renegade):** unarmored AC 10 + Dex + Cha.
- **Thick Hide (Primal Aspect):** +1 AC.
- **Conditional AC bonuses** as toggleable effects (turn on in the Effects tab): Upgrade Algorithm (+2 while Hardlight Armory is active), Borrowed Time (+1 while concentrating on Haste), Abyssal Parasite (+2 while under Mage Armor).

## v0.5.3 fixes

- **Species:** added the 21 Overdrive Expansion species (Benthos to Zeticulan); 42 species total. Fixed species art: most species icons were a yellow page decoration instead of the character art. Each species description now also shows the full portrait.
- **Creature art and tokens:** creatures no longer use page decorations or background scenes as art. Creatures without their own picture in the books use Foundry's default token.
- **Invention Specialist (Machinist):** now asks you to choose Armory, Hypertech or Robotics. Armory grants Martial weapons and Heavy armor. Hypertech gives 2 Machinist cantrips and Expertise in a skill. Robotics gives Autonomous Assistant at will.
- **Passive traits now automated:** damage resistances (15 traits/feats) and Climb/Swim/Burrow/Fly speeds (11).
- **Missing saves:** 11 monster attacks with a rider saving throw now have a Save button, as do Shockwave/Anchoring/Debilitating Smite and Hungering Void.
- **Limited uses added:** Deploy Turret, Symbiotic Carnage, Inescapable Hunt, Chrono Control, Roaring Devastation, Reconstitution.

## v0.5.4 fixes

- **Disciple:** gets an Unarmed Strike weapon at level 1 (Combat Tradition die + Dex), with a Bonus Unarmed Strike button.
- **Symmetric – Harmonic Weapon (level 3):** feature added; choose a Harmonic Combat Staff or two Harmonic Sabers (no Powered property, Necrotic/Radiant damage option, Bonus Action attack).
- **Symmetric – Harmony's Balance:** Shift to Vital / Shift to Somber buttons apply the balance effect; Lesser Restoration and Hold Person cast for 2 Essence Points.
- **Boomdoctor – Impromptu Bomb:** 2d6 of each of two chosen types (4d6 total), 2d8 each from level 9, Dex save for half, 10-ft sphere at 60 ft; Compositions tracked (twice Int mod, min 2).
- **Zorbrak – Scything Claws:** now a weapon (1d8 Slashing, Finesse) in your inventory.

## v0.5.5 fixes

- **Cryptist – Mystery of the Duel:** new **Bind Weapon** button (Bonus Action). Drop any weapon on the chat card: it becomes your bound weapon (proficient, Spellcasting Focus, attacks/damage use your spellcasting ability, Necrotic/Psychic/Radiant damage option). Remove the enchantment from the weapon's Effects tab to end the bond.
- **Duelist's Due:** damage button for the extra 1d6 Necrotic/Psychic/Radiant.

## v0.6.0

- **Neon Odyssey character sheet:** pick "Neon Odyssey Sheet" in a character's Sheet configuration (or enable *Neon Odyssey Sheet by Default* in module settings). Neon/synthwave theme in a Tidy-style card layout, renamed tabs (Outrunner, Gear, Abilities, Spells, Status, Dossier), a Galactic Notes ($) panel, Computers/Technology quick-roll buttons, highlighted Computers and Technology skills, and Galactic Notes as the only currency shown. The standard dnd5e sheet is unchanged.
- **Sci-fi icons:** every item and spell in the Equipment and Spells compendiums has a neon icon (items in rounded squares, spells in circles), chosen by item type/name and spell theme/school. Regenerate with `tools/neon_icons.py`.

## v0.6.1

- **Tidy 5e Sheets support:** with [Tidy 5e Sheets](https://github.com/kgar/foundry-vtt-tidy-5e-sheets) (14.x) active, its character sheet gets the Neon Odyssey look: neon pink/orange/yellow headers, cyan accents, synthwave background, highlighted Computers and Technology, a Galactic Notes ($) badge in the header, and Galactic Notes as the only currency in Inventory. Turn it off with *Neon Odyssey Theme for Tidy 5e* in module settings. Without Tidy, the Neon Odyssey Sheet from v0.6.0 is still available.

## v0.6.2

- **Weightless Galactic Notes:** Galactic Notes ($) never add weight, on characters or in containers, even with dnd5e's *Track Currency Weight* setting on. Other coins still weigh as normal.

## v0.6.3

- **Weapon Protocols (Commando):** use counter (2/3/4/5/6 at Soldier levels 3/5/9/13/17, back on a Short or Long Rest) and one button per option: Plasma Charge, Resolve Breaker (penalty die), Rocket Launch (Dex save, DC 8 + Str/Dex + PB) and Suppressive Fire. Advanced Arsenal upgrades (level 10) apply automatically, including the extra 1d8 Force for Resolve Breaker.
- **Warzone Supremacy:** Dreadnought reaction button rolls 1d10 + Soldier level and spends a Frontline Rally use.
- **Saurian:** Natural Weapon is now a weapon (1d6, pick Piercing/Slashing/Bludgeoning). Sharptooth has a Bonus Action Bite plus Feeding Bite extra damage (PB) and healing (Con + PB), once per Short or Long Rest.
- **Rivet Turret:** full stat block (AC 17, HP 5 × Machinist level, Necrotic resistance, Poison/Psychic immunity, 60 ft fly) with Flash Charge (Con save or Blinded), Rivet Burst, Plasma Arc and Relocate buttons that use your spell attack and save DC.
- **Broken icons:** items on existing characters that pointed at old dnd5e icon paths are repaired automatically when the GM loads the world.

## v0.6.4

- **Tidy 5e tab names:** with the Neon Odyssey theme for Tidy 5e on, the character sheet tabs use the book terms: Outrunner, Gear, Spells, Abilities, Status and Dossier (Sheet and Journal keep their names).

## v0.6.5

- **Species speeds:** Saurian no longer gets Swim and Fly from the species itself (they come from the Deepfin and Skywing lineages), Bitling now chooses one Arcade Archetype (Soaring, Strong or Swift) instead of getting all three, so Fly/Climb come only from Soaring/Strong, and Murexian's Traversal has Burrow and Climb effects to switch on (pick one). Wings of Night (Varg) carries its own Fly Speed.

## Credits

Item and spell icon glyphs are from [Font Awesome Free](https://fontawesome.com) by Fonticons, Inc., licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); the neon styling was added for this module.
