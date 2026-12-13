const MODULE_ID = "neon-odyssey";

/* Cryptist Occult Magic: slots by Cryptist level (3 at 7, 4 at 13, 5 at 19). Slot level follows standard Pact Magic. */
const CRYPTIST_SLOTS = [1, 2, 2, 2, 2, 2, 3, 3, 3, 3, 3, 3, 4, 4, 4, 4, 4, 4, 5, 5];
const PACT_SLOT_LEVEL = level => level >= 9 ? 5 : Math.ceil(level / 2);

Hooks.once("init", () => {
  const cfg = CONFIG.DND5E;
  cfg.skills.cmp ??= { label: "Computers", ability: "int", fullKey: "computers", icon: "modules/neon-odyssey/icons/neon/i-laptop-code-cyan.webp" };
  cfg.skills.tec ??= { label: "Technology", ability: "int", fullKey: "technology", icon: "modules/neon-odyssey/icons/neon/i-microchip-cyan.webp" };
  /* Neon weapons replace the D&D base weapons, so proficiency and Weapon Mastery choices list the book weapons. */
  const NEON_WEAPONS = { assaultrifle: "S2woClmSl0ddigAd", blastpistol: "b7XV14OuLCum3RcN", breachrifle: "0qjUeR99Upfd5XxS", breakeraxe: "SCKysecQaNXRVEDo", breakersword: "D3KxwO265LaqvvXX", combataxe: "YSAFROk9gSgqwVLV", combatbaton: "EsPLEJqlzQpKjYPc", combathammer: "hV3MMYLDjVQR2Tsb", combatknife: "X5ZXb9kXpoXrQoSL", combatstaff: "h6DsW5a6NAl70hgS", combatsword: "Yc5QzdGvGPDA5Ln7", concussionmaul: "mP2P2YVvdU5wR4Kv", duelingblade: "iW4rqnIdlTcye9gW", filamentwhip: "5xJ2aEj2zdNLU91i", handcannon: "cBfDJQNbmxsLuMZn", hatchet: "65mMydlIMkT5AeZr", heavylaserpistol: "37FcIBrVmMZ7kKJZ", heavylaserrifle: "cO5YVdDZiO7AS42L", heavypistol: "2rlXk2lIwDSvTahg", hookblade: "YVw4kUhv4J6niFFj", lasercarbine: "HdR5RWBYJDdhcF5Z", laserrifle: "T6pxNlAzbw6cY80F", lightlaserpistol: "xFvEJzE9dVlaWAX4", lightmachinegun: "5dn22xxbMQeuPHAR", lightpistol: "3ywBa1QwDkNzC4xS", magflail: "kZpSkF1JlLtouNpt", nanoedgespear: "qn5NQ6HUqXqVBITC", plasmapistol: "t7AEGsh61W9VsNYc", plasmarifle: "VgYovzlUKssAjOsh", powerfist: "paxFOI16H1TOrkeU", powerglaive: "os7eo8yBQhoXH1nl", pulsecannon: "0D3fqysXxfCTrB94", quickblade: "A8daMaB6ejVVgyIZ", repeatinglaser: "RL33Ft5YTWBhOOlX", saber: "wUoh9qUDDP9ssnMf", scatterblast: "pum1HDE5VeeueSHG", shockknuckles: "UoSL6ueSI3Z3n58d", shocklance: "pKPYDE1NUBfmqVCb", shocksap: "XRmWN87LAj7ecc9J", shotgun: "CEgtCwJrW1cRyWPI", sniperrifle: "WQfmBiZHCdLyIH40", submachinegun: "S8wJgGsBhNUDn0z0", throwingblade: "KkdtqEOc0tByEcUR", throwinghammer: "UqZrR1PmspnBJi1y", vibroclaw: "M5V7mxWUhukoGUyk", vibropike: "O08lJ0gjo19eeFEJ", vibrospear: "xreIL3W8ak9fz1j7" };
  for ( const key of Object.keys(cfg.weaponIds) ) delete cfg.weaponIds[key];
  for ( const [key, id] of Object.entries(NEON_WEAPONS) ) cfg.weaponIds[key] = `Compendium.neon-odyssey.items.Item.${id}`;
  const subtypes = cfg.featureTypes?.class?.subtypes;
  if ( subtypes ) Object.assign(subtypes, {
    esotericSecret: "Esoteric Secret",
    psiShaping: "Psi Shaping Option",
    hypertechSchematic: "Hypertech Schematic",
    primalForm: "Primal Form",
    primalAspect: "Primal Aspect"
  });
});

Hooks.on("dnd5e.preparePactSlots", (spells, actor, progression) => {
  if ( !actor?.items ) return;
  const cryptist = actor.items.find(i => (i.type === "class") && (i.system.identifier === "cryptist"));
  if ( !cryptist ) return;
  const level = Math.clamp(progression.pact ?? 0, 0, 20);
  const slot = spells.pact ??= { value: 0 };
  slot.type = "pact";
  slot.label = game.i18n.localize("DND5E.SPELLCASTING.METHODS.Pact.label");
  const override = Number.isNumeric(slot.override) ? Math.max(parseInt(slot.override), 0) : null;
  if ( !level && (override === null) ) return false;
  slot.max = override ?? CRYPTIST_SLOTS[level - 1] ?? 0;
  slot.level = slot.max ? PACT_SLOT_LEVEL(Math.max(level, 1)) : 0;
  slot.value = Math.clamp(slot.value ?? 0, 0, slot.max) || 0;
  return false;
});

Hooks.once("ready", () => console.log(`${MODULE_ID} | Neon Odyssey content ready`));

/* Equipment: Galactic Notes currency and Neon Odyssey weapon properties. */
Hooks.once("init", () => {
  const cfg = CONFIG.DND5E;
  cfg.currencies.gn ??= { label: "Galactic Notes", abbreviation: "$", conversion: 50, icon: "systems/dnd5e/icons/currency/platinum.webp" };
  const props = {
    powered: "Powered", burst: "Burst", braced: "Braced", closeQuarters: "Close Quarters",
    reload: "Reload", scatter: "Scatter", pummel: "Pummel"
  };
  for ( const [key, label] of Object.entries(props) ) {
    cfg.itemProperties[key] ??= { label };
    cfg.validProperties.weapon?.add(key);
  }
  cfg.weaponMasteries.collateral ??= { label: "Collateral" };
});

/* Neon Odyssey languages. */
Hooks.once("init", () => {
  const names = ["Smuggler’s Slang", "Hadalic", "Sideric", "Pixlish", "Dissonant", "Ryliath", "Lyric", "SIGNAL", "Clysmic",
    "Solari", "Promean", "Astronian", "Yaungu", "Boru", "Magmari", "Typhan", "Selash", "Zoic", "Marsoom", "Zeticulan",
    "Oculok", "Navili", "Chroma", "Phytoss", "Shensi", "Sleemese", "Nimboo", "Khora", "Ossik", "Volcar", "Goro", "Yoggoth",
    "Morlith", "Noxilus", "Rosidian", "Kharabis"];
  const children = Object.fromEntries(names.map(n => [n.toLowerCase().replace(/[^a-z0-9]+/g, ""), n]));
  CONFIG.DND5E.languages.neonOdyssey ??= { label: "Neon Odyssey", selectable: false, children };
});

// Cryptist and Esper may use Intelligence or Charisma as their spellcasting ability.
const FLEX_CASTERS = new Set(["cryptist", "esper"]);
Hooks.on("createItem", async (item, options, userId) => {
  if ( (userId !== game.user.id) || (item.type !== "class") || !FLEX_CASTERS.has(item.system.identifier) ) return;
  if ( (item.parent?.type !== "character") || item.getFlag("neon-odyssey", "abilityChosen") ) return;
  const choice = neonChooseCastingAbility(item);
  game.modules.get(MODULE_ID).abilityChoice = choice;
  await choice;
});
async function neonChooseCastingAbility(item) {
  const ability = await foundry.applications.api.DialogV2.wait({
    window: { title: `${item.name}: Spellcasting Ability` },
    content: `<p>Choose your ${item.name} spellcasting ability.</p>`,
    buttons: [
      { action: "int", label: CONFIG.DND5E.abilities.int.label },
      { action: "cha", label: CONFIG.DND5E.abilities.cha.label, default: true }
    ],
    rejectClose: false
  }) ?? "cha";
  await item.update({ "system.spellcasting.ability": ability, "flags.neon-odyssey.abilityChosen": true });
}

/* Primeval Cryptist: Shield of the Elements (10 + Con + spellcasting ability, no armor). */
Hooks.once("init", () => {
  CONFIG.DND5E.armorClasses.neonShieldOfElements ??= {
    label: "Shield of the Elements",
    formula: "10 + @abilities.con.mod + @attributes.spell.mod",
    armored: false
  };
});

/* Disciple weapons: the Combat Tradition die attack deals the weapon's own damage type. */
Hooks.on("dnd5e.preRollDamageV2", config => {
  const activity = config.subject;
  if ( !activity?.flags?.[MODULE_ID]?.discipleDie ) return;
  const types = Array.from(activity.item?.system.damage?.base?.types ?? []);
  if ( !types.length ) return;
  for ( const roll of config.rolls ?? [] ) {
    roll.options ??= {};
    if ( roll.options.types?.length || roll.options.type ) continue;
    roll.options.types = types;
    roll.options.type = types[0];
  }
});

/* Primeval Cryptist: Archaic Element lets spell and weapon damage switch to a mastered type and ignore Resistance to it. */
function archaicElements(actor) {
  return (actor?.items ?? [])
    .map(i => /^archaic-element-(\w+)$/.exec(i.system.identifier ?? "")?.[1])
    .filter(t => t && (t in CONFIG.DND5E.damageTypes));
}

Hooks.on("dnd5e.preRollDamageV2", (config, dialog, message) => {
  const activity = config.subject;
  const item = activity?.item;
  if ( !["spell", "weapon"].includes(item?.type) ) return;
  const mastered = archaicElements(item.actor);
  if ( !mastered.length ) return;
  for ( const roll of config.rolls ?? [] ) {
    const types = roll.options?.types ?? (roll.options?.type ? [roll.options.type] : []);
    if ( !types.length || types.some(t => t in CONFIG.DND5E.healingTypes) ) continue;
    roll.options.type ??= types[0];
    roll.options.types = Array.from(new Set([...types, ...mastered]));
  }
  config.applicationOptions ??= {};
  config.applicationOptions.ignore ??= {};
  const ignored = new Set(config.applicationOptions.ignore.resistance ?? []);
  for ( const t of mastered ) ignored.add(t);
  config.applicationOptions.ignore.resistance = ignored;
});

// dnd5e before 6.1 has no card-level application options: ignore the Resistance when the damage is applied.
Hooks.on("dnd5e.preCalculateDamage", (actor, damages, options) => {
  const msg = options.originatingMessage;
  if ( !msg || msg.system?.getDamageApplicationOptions || (options.ignore === true) ) return;
  const item = msg.getAssociatedItem?.();
  if ( !["spell", "weapon"].includes(item?.type) ) return;
  const mastered = archaicElements(item.actor ?? msg.getAssociatedActor?.());
  if ( !mastered.length ) return;
  options.ignore ??= {};
  options.ignore.resistance = new Set([...(options.ignore.resistance ?? []), ...mastered]);
});

/* Mutually exclusive effects (e.g. Symmetric Vital/Somber balance): applying one removes the others in its group. */
Hooks.on("createActiveEffect", async (effect, options, userId) => {
  if ( userId !== game.user.id ) return;
  const group = effect.getFlag("neon-odyssey", "exclusive");
  const actor = effect.target ?? (effect.parent instanceof Actor ? effect.parent : null);
  if ( !group || !(actor instanceof Actor) ) return;
  const others = actor.appliedEffects.filter(e => (e.id !== effect.id) && (e.getFlag("neon-odyssey", "exclusive") === group));
  for ( const e of others ) await e.delete();
});

// Galactic Notes are digital credits: they never count toward encumbrance or container weight.
function withoutGalacticNotes(model, fn) {
  const currency = model?.currency;
  const gn = currency?.gn;
  if ( !gn ) return fn();
  currency.gn = 0;
  try { return fn(); } finally { currency.gn = gn; }
}

Hooks.once("init", () => {
  const AF = dnd5e?.dataModels?.actor?.AttributesFields;
  if ( typeof AF?.prepareEncumbrance === "function" ) {
    const original = AF.prepareEncumbrance;
    AF.prepareEncumbrance = function(...args) {
      return withoutGalacticNotes(this, () => original.apply(this, args));
    };
  } else console.warn("neon-odyssey | could not make Galactic Notes weightless for actors");

  const patched = new Set();
  const models = [...Object.values(CONFIG.Item.dataModels ?? {}), ...Object.values(CONFIG.Actor.dataModels ?? {})];
  for ( const model of models ) {
    for ( let proto = model?.prototype; proto && proto !== Object.prototype; proto = Object.getPrototypeOf(proto) ) {
      if ( patched.has(proto) ) continue;
      patched.add(proto);
      const desc = Object.getOwnPropertyDescriptor(proto, "currencyWeight");
      if ( !desc?.get ) continue;
      Object.defineProperty(proto, "currencyWeight", {
        ...desc,
        get() { return withoutGalacticNotes(this, () => desc.get.call(this)); }
      });
    }
  }
});

// Repair item and activity icons that point at dnd5e paths which no longer exist (copies made from older module versions).
const NEON_IMG_FIX = {
  "systems/dnd5e/icons/svg/action/attack.svg": "systems/dnd5e/icons/svg/activity/attack.svg",
  "systems/dnd5e/icons/svg/action/magic.svg": "systems/dnd5e/icons/svg/activity/cast.svg",
  "systems/dnd5e/icons/svg/action/move.svg": "systems/dnd5e/icons/svg/action/dash.svg",
  "systems/dnd5e/icons/svg/action/disengage.svg": "systems/dnd5e/icons/svg/activity/forward.svg",
  "systems/dnd5e/icons/svg/action/restore-use.svg": "systems/dnd5e/icons/svg/activity/heal.svg",
  "systems/dnd5e/icons/svg/action/push.svg": "systems/dnd5e/icons/svg/activity/utility.svg",
  "systems/dnd5e/icons/svg/action/dodge.svg": "systems/dnd5e/icons/svg/activity/utility.svg",
  "icons/magic/unholy/orb-colllecting-energy-green.webp": "icons/magic/unholy/orb-collecting-energy-green.webp",
  "icons/sundries/books/book-embossed-bound-purple.webp": "icons/sundries/books/book-embossed-bound-brown.webp"
};

function neonImageFixes(item) {
  const update = {};
  if ( NEON_IMG_FIX[item.img] ) update.img = NEON_IMG_FIX[item.img];
  for ( const activity of item.system?.activities ?? [] ) {
    if ( NEON_IMG_FIX[activity.img] ) update[`system.activities.${activity.id}.img`] = NEON_IMG_FIX[activity.img];
  }
  return Object.keys(update).length ? { _id: item.id, ...update } : null;
}

Hooks.once("ready", async () => {
  if ( !game.user.isGM ) return;
  let fixed = 0;
  try {
    const worldItems = game.items.map(neonImageFixes).filter(Boolean);
    if ( worldItems.length ) { await Item.updateDocuments(worldItems); fixed += worldItems.length; }
    for ( const actor of game.actors ) {
      const updates = actor.items.map(neonImageFixes).filter(Boolean);
      if ( updates.length ) { await actor.updateEmbeddedDocuments("Item", updates); fixed += updates.length; }
    }
    if ( fixed ) console.log(`neon-odyssey | repaired ${fixed} item icon(s)`);
  } catch (err) {
    console.error("neon-odyssey | icon repair failed", err);
  }
});

/* Resolve "type:identifier" item-uses consumption targets to the actor's real item IDs. */
const NEON_TARGET_REF = /^([a-z]+):([a-z0-9-]+)$/;

function neonTargetUpdates(actor) {
  const updates = [];
  for ( const item of actor.items ) {
    const update = {};
    for ( const activity of item.system.activities ?? [] ) {
      const targets = activity.consumption?.targets ?? [];
      let changed = false;
      const data = targets.map(t => {
        const obj = t.toObject?.() ?? { ...t };
        const m = (obj.type === "itemUses") && NEON_TARGET_REF.exec(obj.target ?? "");
        if ( !m ) return obj;
        const found = actor.items.find(i => (i.type === m[1]) && (i.system.identifier === m[2]));
        if ( !found ) return obj;
        changed = true;
        return { ...obj, target: found.id };
      });
      if ( changed ) update[`system.activities.${activity.id}.consumption.targets`] = data;
    }
    if ( Object.keys(update).length ) updates.push({ _id: item.id, ...update });
  }
  return updates;
}

const neonPendingTargets = new Map();
function neonResolveTargets(actor) {
  if ( !actor || (actor.documentName !== "Actor") || !actor.isOwner ) return;
  clearTimeout(neonPendingTargets.get(actor.uuid));
  neonPendingTargets.set(actor.uuid, setTimeout(async () => {
    neonPendingTargets.delete(actor.uuid);
    const updates = neonTargetUpdates(actor);
    if ( updates.length ) await actor.updateEmbeddedDocuments("Item", updates).catch(err =>
      console.error("neon-odyssey | consumption target repair failed", err));
  }, 300));
}

Hooks.on("createItem", (item, options, userId) => {
  if ( userId === game.user.id ) neonResolveTargets(item.parent);
});
Hooks.on("updateItem", (item, changes, options, userId) => {
  if ( (userId === game.user.id) && foundry.utils.hasProperty(changes, "system.identifier") ) neonResolveTargets(item.parent);
});
Hooks.once("ready", () => {
  if ( !game.user.isGM ) return;
  for ( const actor of game.actors ) neonResolveTargets(actor);
});

/* Surge: one window for the Resistances and every Surge-linked ability the Juggernaut has, then apply them together. */
const SURGE_TYPES = ["bludgeoning", "fire", "lightning", "piercing", "radiant", "slashing"];
const SURGE_LINKS = {
  "call-the-power": [{ name: "Heroic Alter-Ego" }, { name: "Mythic Presence", max: 13 }, { name: "Glorious Presence", min: 14 }],
  "mythic-awakening": [{ name: "Sight Beyond Sight" }],
  "master-of-the-eternal": [{ name: "Eternal Hero" }],
  "rampaging-destruction": [{ name: "Titanic Surge", off: true }]
};
const HEROIC_RESOLVE = { int: "Intelligence", wis: "Wisdom", cha: "Charisma" };
const cap = t => `${t.charAt(0).toUpperCase()}${t.slice(1)}`;

function neonSurgeLinks(actor) {
  const level = actor.classes?.juggernaut?.system.levels ?? 20;
  const links = [];
  for ( const it of actor.items ) {
    for ( const l of SURGE_LINKS[it.system.identifier] ?? [] ) {
      if ( (l.min && (level < l.min)) || (l.max && (level > l.max)) ) continue;
      const effect = it.effects.find(e => e.name === l.name);
      if ( effect ) links.push({ ...l, item: it, effect, key: `link${links.length}` });
    }
  }
  return links;
}

Hooks.on("dnd5e.postUseActivity", async (activity) => {
  const item = activity.item;
  const actor = item?.actor;
  if ( !actor?.isOwner || (item.system.identifier !== "surge") || (activity.type !== "utility") ) return;
  const pickRes = !actor.items.some(i => i.system.identifier === "master-of-the-eternal");
  const awakening = actor.items.find(i => i.system.identifier === "mythic-awakening");
  const links = neonSurgeLinks(actor);
  let content = "";
  if ( pickRes ) content += `<fieldset><legend>Choose 3 Resistances</legend>${SURGE_TYPES.map(t =>
    `<label style="display:block"><input type="checkbox" name="${t}"> ${CONFIG.DND5E.damageTypes[t]?.label ?? t}</label>`).join("")}</fieldset>`;
  if ( awakening ) content += `<fieldset><legend>Heroic Resolve</legend><label>Add your Strength bonus to saves using
    <select name="resolve">${Object.entries(HEROIC_RESOLVE).map(([k, v]) => `<option value="${k}">${v}</option>`).join("")}</select></label></fieldset>`;
  if ( links.length ) content += `<fieldset><legend>Surge abilities</legend>${links.map(l =>
    `<label style="display:block"><input type="checkbox" name="${l.key}" ${l.off ? "" : "checked"}> ${l.name} <small>(${l.item.name})</small></label>`).join("")}</fieldset>`;
  const chosen = await foundry.applications.api.DialogV2.wait({
    window: { title: "Activate Surge" },
    content,
    buttons: [{ action: "ok", label: "Surge", default: true, callback: (event, button) => {
      const f = button.form.elements;
      return {
        res: pickRes ? SURGE_TYPES.filter(t => f[t]?.checked).slice(0, 3) : [],
        resolve: f.resolve?.value,
        links: links.filter(l => f[l.key]?.checked)
      };
    } }],
    rejectClose: false
  });
  if ( !chosen ) return;
  const toData = (e, src) => {
    const o = e.toObject();
    delete o._id;
    Object.assign(o, { transfer: false, disabled: false, origin: src.uuid });
    foundry.utils.setProperty(o, `flags.${MODULE_ID}.surge`, true);
    return o;
  };
  const names = new Set(["Surge", ...chosen.res.map(t => `Surge Resistance: ${cap(t)}`)]);
  const data = item.effects.filter(e => names.has(e.name)).map(e => toData(e, item));
  for ( const l of chosen.links ) data.push(toData(l.effect, l.item));
  const resolve = awakening?.effects.find(e => e.name === `Heroic Resolve: ${HEROIC_RESOLVE[chosen.resolve]}`);
  if ( resolve ) data.push(toData(resolve, awakening));
  const old = actor.effects.filter(e => e.getFlag(MODULE_ID, "surge")).map(e => e.id);
  if ( old.length ) await actor.deleteEmbeddedDocuments("ActiveEffect", old);
  if ( data.length ) await actor.createEmbeddedDocuments("ActiveEffect", data);
});

/* Auras: Mythic / Glorious Presence and the Enforcer's Zone of Safety give allied tokens in range their bonus. */
const NEON_AURAS = { "Mythic Presence": 10, "Glorious Presence": 30 };
function neonAurasOf(actor) {
  if ( !actor ) return [];
  const out = [];
  const e = actor.effects.find(e => !e.disabled && !e.isSuppressed && NEON_AURAS[e.name] && !e.getFlag(MODULE_ID, "auraFrom"));
  if ( e ) {
    const changes = [{ key: "system.bonuses.abilities.save", type: "add", value: "+1d4", phase: "initial" }];
    out.push({ kind: "presence", name: e.name, radius: NEON_AURAS[e.name], img: e.img, origin: e.uuid, changes, color: e.name === "Glorious Presence" ? 0xffd23f : 0xff2bd6,
      text: "add 1d4 to saving throws" });
  }
  const zone = actor.items.find(i => i.system.identifier === "zone-of-safety");
  if ( zone && !actor.statuses?.has("incapacitated") ) {
    const has = id => actor.items.some(i => i.system.identifier === id);
    const bonus = Math.max(1, actor.system.abilities?.cha?.mod ?? 0);
    const changes = [{ key: "system.bonuses.abilities.save", type: "add", value: `+${bonus}`, phase: "initial" }];
    const parts = [`+${bonus} to saving throws`];
    if ( has("fearless-conviction") ) { changes.push({ key: "system.traits.ci.value", type: "add", value: "frightened", phase: "initial" }); parts.push("Immunity to Frightened"); }
    if ( has("harmonic-vigil") ) {
      for ( const t of ["necrotic", "radiant"] ) changes.push({ key: "system.traits.dr.value", type: "add", value: t, phase: "initial" });
      parts.push("Resistance to Necrotic and Radiant");
    }
    out.push({ kind: "zone", name: "Zone of Safety", radius: actor.system.scale?.enforcer?.aura?.value ?? 10, img: zone.img, origin: zone.uuid,
      changes, color: 0x2bf0ff, text: parts.join(", ") });
  }
  return out;
}
function neonTokenGap(a, b, scene) {
  const size = scene.grid.size;
  const gx = Math.max(0, b.x - (a.x + (a.width * size)), a.x - (b.x + (b.width * size)));
  const gy = Math.max(0, b.y - (a.y + (a.height * size)), a.y - (b.y + (b.height * size)));
  return ((Math.max(gx, gy) / size) * scene.grid.distance) + scene.grid.distance;
}
async function neonRefreshAuras(scene) {
  if ( !scene || !game.users.activeGM?.isSelf ) return;
  const sources = scene.tokens.filter(t => t.actor).flatMap(t => neonAurasOf(t.actor).map(a => ({ token: t, ...a })));
  for ( const t of scene.tokens ) {
    const actor = t.actor;
    if ( !actor ) continue;
    const want = {};
    for ( const s of sources ) {
      if ( (s.token === t) || (s.token.actor === actor) || (s.token.disposition !== t.disposition) || (neonTokenGap(s.token, t, scene) > s.radius) ) continue;
      if ( !want[s.kind] || (s.radius > want[s.kind].radius) ) want[s.kind] = s;
    }
    const have = actor.effects.filter(e => e.getFlag(MODULE_ID, "auraFrom"));
    const keep = new Set();
    for ( const e of have ) {
      const w = Object.values(want).find(w => (e.getFlag(MODULE_ID, "auraFrom") === w.token.uuid) && (e.name === `${w.name} (Aura)`)
        && (JSON.stringify(e.system?.changes?.map(c => c.value) ?? []) === JSON.stringify(w.changes.map(c => c.value))));
      if ( w ) keep.add(w);
    }
    const drop = have.filter(e => ![...keep].some(w => (e.getFlag(MODULE_ID, "auraFrom") === w.token.uuid) && (e.name === `${w.name} (Aura)`))).map(e => e.id);
    if ( drop.length ) await actor.deleteEmbeddedDocuments("ActiveEffect", drop.filter(id => actor.effects.has(id))).catch(() => null);
    const add = Object.values(want).filter(w => !keep.has(w)).map(w => ({
      name: `${w.name} (Aura)`, img: w.img, origin: w.origin, type: "base", transfer: false, disabled: false,
      system: { changes: w.changes }, description: `<p>Within ${w.radius} feet of ${w.token.name}: ${w.text}.</p>`,
      flags: { [MODULE_ID]: { auraFrom: w.token.uuid } }
    }));
    if ( add.length ) await actor.createEmbeddedDocuments("ActiveEffect", add).catch(() => null);
  }
}
let neonAuraTimer = null;
let neonAuraScene = null;
let neonAuraBusy = false;
function neonQueueAuras(actor, scene) {
  if ( canvas?.ready ) for ( const t of actor?.getActiveTokens?.() ?? [] ) t.renderFlags?.set({ refreshState: true });
  neonAuraScene = scene ?? game.scenes.viewed ?? game.scenes.active;
  if ( neonAuraTimer ) return;
  neonAuraTimer = setTimeout(async () => {
    neonAuraTimer = null;
    if ( neonAuraBusy ) return neonQueueAuras(null, neonAuraScene);
    neonAuraBusy = true;
    try { await neonRefreshAuras(neonAuraScene); }
    catch(err) { console.error("neon-odyssey | aura refresh failed", err); }
    finally { neonAuraBusy = false; }
  }, 250);
}
Hooks.on("updateToken", (token, changes) => {
  if ( ["x", "y", "width", "height", "disposition"].some(k => k in changes) ) neonQueueAuras(null, token.parent);
});
Hooks.on("createToken", token => neonQueueAuras(null, token.parent));
Hooks.on("deleteToken", token => neonQueueAuras(null, token.parent));
Hooks.on("canvasReady", () => neonQueueAuras());
for ( const h of ["createActiveEffect", "updateActiveEffect", "deleteActiveEffect"] ) Hooks.on(h, effect => {
  if ( effect.getFlag(MODULE_ID, "auraFrom") ) return;
  if ( NEON_AURAS[effect.name] || effect.statuses?.has("incapacitated") ) neonQueueAuras(effect.parent);
});
for ( const h of ["createItem", "deleteItem"] ) Hooks.on(h, item => {
  if ( ["zone-of-safety", "fearless-conviction", "harmonic-vigil"].includes(item.system?.identifier) ) neonQueueAuras(item.parent);
});
Hooks.on("updateActor", (actor, changes) => {
  if ( foundry.utils.hasProperty(changes, "system.abilities.cha") && actor.items.some(i => i.system.identifier === "zone-of-safety") ) neonQueueAuras(actor);
});
Hooks.on("refreshToken", token => {
  const auras = neonAurasOf(token.actor);
  let g = token.neonAura;
  if ( !auras.length ) { if ( g ) g.visible = false; return; }
  if ( !g || g.destroyed ) g = token.neonAura = token.addChildAt(new PIXI.Graphics(), 0);
  g.clear();
  for ( const aura of auras ) {
    const r = (aura.radius / canvas.grid.distance) * canvas.grid.size;
    g.lineStyle(3, aura.color, 0.9).beginFill(aura.color, 0.06).drawRoundedRect(-r, -r, token.w + (2 * r), token.h + (2 * r), r / 2).endFill();
  }
  g.visible = true;
});

/* Cyberguard Full-System Upgrade: add every Tactical Cybernetics implant the Enforcer doesn't already have. */
Hooks.on("createItem", async (item, options, userId) => {
  const actor = item.parent;
  if ( (userId !== game.user.id) || (item.system?.identifier !== "full-system-upgrade") || !actor ) return;
  const pack = game.packs.get(`${MODULE_ID}.features`);
  const index = await pack.getIndex({ fields: ["system.identifier"] });
  const owned = new Set(actor.items.map(i => i.system.identifier));
  const missing = index.filter(e => e.system?.identifier?.startsWith("implant-") && !owned.has(e.system.identifier));
  const docs = await Promise.all(missing.map(e => pack.getDocument(e._id)));
  if ( docs.length ) await actor.createEmbeddedDocuments("Item", docs.map(d => game.items.fromCompendium(d)));
});

/* Neon Odyssey tools from the book. Core keys with a Neon equivalent point to the Neon item so existing grants show the book name. */
Hooks.once("init", () => {
  const tools = CONFIG.DND5E.tools;
  const I = `Compendium.${MODULE_ID}.items.Item.`;
  const NEON_TOOLS = {
    painter: ["dex", "469Ci9cfRjPurGvA"], brewer: ["int", "57DVSNEEAzuy0P30"], cook: ["wis", "ec86miJotQkOIlaj"],
    alchemist: ["int", "yTNGm8Mlp1gckpKP"], mason: ["str", "ir4TscEIA7h7YHBG"], electronics: ["dex", "QtEnNlpK8ltfZ9gd"],
    engineer: ["dex", "33sXsmnMQakxMFCD"], jeweler: ["int", "znvghkskhrqYeiUe"], mechanic: ["str", "ls9En7asIx46b5et"],
    polymer: ["int", "AaNTKKWGQo5EPgXF"], surveying: ["wis", "WmVo3QzG4etjXFNi"], weaver: ["dex", "mhsFOJedTzJLibht"],
    bypass: ["dex", "7uvYP4Hpk5NqzkQB"], forg: ["dex", "8yxOAgALwDE6AMmB"], gameset: ["dex", "OuSBOtZopTjQZpLI"],
    disg: ["cha", "zc9lxJDbkrn3oAq8"], navg: ["wis", "uBf4FF5qHapyAgXz"],
    herb: ["int", "3L3ZSmaDIPpkc9HJ"], spiking: ["int", "Rt7adqDDyIE4taqD"], pois: ["int", "BtfnXgHN6AsXeJVt"],
    brass: ["cha", "neonInstBrass001"], drumpad: ["cha", "neonInstDrumPad1"], drumkit: ["cha", "neonInstDrumKit1"],
    keytar: ["cha", "neonInstKeytar01"], synth: ["cha", "neonInstSynth001"], mic: ["cha", "neonInstMicro001"],
    woodwind: ["cha", "neonInstWoodWnd1"], eviolin: ["cha", "neonInstEViolin1"], eguitar: ["cha", "neonInstEGuitar1"],
    ebass: ["cha", "neonInstEBass001"]
  };
  for ( const [key, [ability, id]] of Object.entries(NEON_TOOLS) ) tools[key] = { ...(tools[key] ?? {}), ability, id: `${I}${id}` };
  /* Hide D&D tools and instruments without a Neon equivalent. */
  for ( const key of Object.keys(tools) ) if ( !(key in NEON_TOOLS) ) delete tools[key];
  const neonToolTypes = { art: "Crafter’s Tools", game: "Game Sets", music: "Musician’s Instruments" };
  Object.assign(CONFIG.DND5E.toolTypes, neonToolTypes);
  Object.assign(CONFIG.DND5E.toolProficiencies, neonToolTypes);
});
function neonMalwareStatus() {
  const icon = f => `modules/${MODULE_ID}/icons/neon/${f}.webp`;
  for ( const s of [
    { id: "malware", name: "Malware", img: icon("s-biohazard-lime"), _id: "neonmalware00000" },
    { id: "infection-vector", name: "Infection Vector", img: icon("s-shield-virus-lime"), _id: "neoninfvector000" },
    { id: "infected", name: "Infected", img: icon("s-virus-pink"), _id: "neoninfected0000" }
  ] ) if ( !CONFIG.statusEffects.some(e => e.id === s.id) ) CONFIG.statusEffects.push(s);
}
Hooks.once("setup", neonMalwareStatus);
Hooks.once("ready", neonMalwareStatus);

/* Virus Malware: -1d6 on the next D20 Test (works for NPCs too), then the status is removed after that roll. */
const neonMalwareActor = subject => subject instanceof Actor ? subject : subject?.actor;
Hooks.on("dnd5e.preRollD20TestV2", config => {
  const actor = neonMalwareActor(config?.subject);
  if ( !actor?.statuses?.has("malware") ) return;
  config.rolls ??= [{}];
  const roll = config.rolls[0] ??= {};
  roll.parts = [...(roll.parts ?? []), "-1d6"];
});
for ( const name of ["AbilityCheck", "SavingThrow", "Skill", "ToolCheck", "Attack", "Concentration"] ) {
  Hooks.on(`dnd5e.roll${name}`, (rolls, data) => {
    const actor = neonMalwareActor(data?.subject);
    if ( !actor?.isOwner ) return;
    const ids = actor.effects.filter(e => e.statuses?.has("malware")).map(e => e.id);
    if ( ids.length ) actor.deleteEmbeddedDocuments("ActiveEffect", ids).catch(() => null);
  });
}

/* Virus Infection Vector: Infected attackers have Disadvantage on ability checks and attack rolls until the start of their next turn. */
for ( const name of ["AbilityCheck", "Attack"] ) {
  Hooks.on(`dnd5e.preRoll${name}V2`, config => {
    if ( !neonMalwareActor(config?.subject)?.statuses?.has("infected") ) return;
    config.rolls ??= [{}];
    const roll = config.rolls[0] ??= {};
    roll.options = { ...(roll.options ?? {}), disadvantage: true };
  });
}
const neonStatusIds = (actor, status, filter = () => true) =>
  actor?.effects.filter(e => e.statuses?.has(status) && filter(e)).map(e => e.id) ?? [];
Hooks.on("updateCombat", (combat, change) => {
  if ( !game.users.activeGM?.isSelf || !(("turn" in change) || ("round" in change)) ) return;
  const actor = combat.combatant?.actor;
  const ids = neonStatusIds(actor, "infected");
  if ( ids.length ) actor.deleteEmbeddedDocuments("ActiveEffect", ids).catch(() => null);
});
/* Infusing a new host ends the previous one. */
Hooks.on("createActiveEffect", effect => {
  if ( !game.users.activeGM?.isSelf || !effect.statuses?.has("infection-vector") || !effect.origin ) return;
  const actors = new Set([...game.actors, ...(canvas?.scene?.tokens.map(t => t.actor) ?? [])].filter(Boolean));
  for ( const actor of actors ) {
    const ids = neonStatusIds(actor, "infection-vector", e => (e.origin === effect.origin) && (e.id !== effect.id));
    if ( ids.length ) actor.deleteEmbeddedDocuments("ActiveEffect", ids).catch(() => null);
  }
});

/* Gorgonite Gorgon's Gaze: choose the save DC ability when the trait is added. */
Hooks.on("createItem", async (item, options, userId) => {
  if ( (userId !== game.user.id) || (item.system?.identifier !== "gorgons-gaze") || (item.parent?.type !== "character") ) return;
  if ( item.getFlag(MODULE_ID, "abilityChosen") ) return;
  const A = CONFIG.DND5E.abilities;
  const ability = await foundry.applications.api.DialogV2.wait({
    window: { title: "Gorgon's Gaze: Save DC" },
    content: "<p>Choose the ability used for your Gorgon's Gaze save DC (8 + Proficiency Bonus + modifier).</p>",
    buttons: [
      { action: "int", label: A.int.label },
      { action: "wis", label: A.wis.label },
      { action: "cha", label: A.cha.label, default: true }
    ],
    rejectClose: false
  }) ?? "cha";
  const update = { [`flags.${MODULE_ID}.abilityChosen`]: true };
  for ( const a of item.system.activities ) if ( a.type === "save" ) update[`system.activities.${a.id}.save.dc.calculation`] = ability;
  await item.update(update);
});

/* Gorgonite Toxin Resistant: Advantage on Constitution saves while Poisoned (saves to end it). */
async function neonToxinAdvantage(effect, removed) {
  if ( !effect.statuses?.has("poisoned") ) return;
  const actor = effect.parent instanceof Actor ? effect.parent : effect.parent?.parent;
  const toggle = actor?.items.find(i => i.system.identifier === "toxin-resistant")?.effects.find(e => e.name === "Toxin Resistant: Advantage vs Poisoned");
  if ( !toggle ) return;
  const poisoned = actor.effects.some(e => (!removed || (e.id !== effect.id)) && e.statuses?.has("poisoned"));
  if ( toggle.disabled === poisoned ) await toggle.update({ disabled: !poisoned });
}
Hooks.on("createActiveEffect", (effect, options, userId) => { if ( userId === game.user.id ) neonToxinAdvantage(effect, false); });
Hooks.on("deleteActiveEffect", (effect, options, userId) => { if ( userId === game.user.id ) neonToxinAdvantage(effect, true); });

/* ---------------- Vehicles ---------------- */
const NEON_VEHICLE_CLASSES = {
  lightPlanetary: "Light Planetary", heavyPlanetary: "Heavy Planetary", lightMech: "Light Mech", standardMech: "Standard Mech",
  heavyMech: "Heavy Mech", lightStarfighter: "Light Starfighter", standardStarfighter: "Standard Starfighter",
  heavyStarfighter: "Heavy Starfighter", lightTransport: "Light Transport", heavyTransport: "Heavy Transport", capitalShip: "Capital Ship"
};
Hooks.once("init", () => Object.assign(CONFIG.DND5E.vehicleTypes, NEON_VEHICLE_CLASSES));

/* Crew: the first crew member's PB is added to vehicle weapon attacks; also to saves and initiative if proficient with the vehicle class. */
async function neonVehicleCrew(vehicle) {
  if ( (vehicle?.type !== "vehicle") || !vehicle.isOwner ) return;
  const uuids = vehicle.system.crew?.value ?? [];
  const driver = uuids.length ? await fromUuid(uuids[0]).catch(() => null) : null;
  const pb = driver?.system?.attributes?.prof ?? 0;
  const cls = vehicle.getFlag(MODULE_ID, "vehicleClass");
  const tools = driver?.system?.tools ?? {};
  const proficient = !!driver && Object.entries(tools).some(([k, t]) => (t.value >= 1) && ((k === cls) || (k === vehicle.system.details?.type)));
  const driverPB = proficient ? pb : 0;
  const flags = vehicle.flags?.[MODULE_ID] ?? {};
  if ( (flags.crewPB !== pb) || (flags.driverPB !== driverPB) || (flags.driver !== (driver?.name ?? "")) ) {
    await vehicle.update({ [`flags.${MODULE_ID}.crewPB`]: pb, [`flags.${MODULE_ID}.driverPB`]: driverPB, [`flags.${MODULE_ID}.driver`]: driver?.name ?? "" });
  }
  const changes = driverPB ? [
    ...["str", "dex", "con"].map(a => ({ key: `system.abilities.${a}.bonuses.save`, type: "add", value: String(driverPB), phase: "initial" })),
    { key: "system.attributes.init.bonus", type: "add", value: String(driverPB), phase: "initial" }
  ] : [{ key: "system.attributes.init.bonus", type: "add", value: String(pb), phase: "initial" }];
  const existing = vehicle.effects.find(e => e.getFlag(MODULE_ID, "crewEffect"));
  const name = driver ? `Crew: ${driver.name} (PB +${pb}${driverPB ? ", proficient" : ""})` : "Crew: none";
  if ( existing ) { if ( existing.name !== name ) await existing.update({ name, "system.changes": changes }); }
  else await vehicle.createEmbeddedDocuments("ActiveEffect", [{ name, img: "icons/svg/wing.svg", type: "base", system: { changes }, flags: { [MODULE_ID]: { crewEffect: true } } }]);
}
Hooks.on("updateActor", (actor, changes, options, userId) => {
  if ( (userId === game.user.id) && (actor.type === "vehicle") && foundry.utils.hasProperty(changes, "system.crew") ) neonVehicleCrew(actor);
});
Hooks.once("ready", () => { if ( game.user.isGM ) for ( const a of game.actors.filter(a => a.type === "vehicle") ) neonVehicleCrew(a); });
Hooks.on("createActor", (actor, options, userId) => { if ( (userId === game.user.id) && (actor.type === "vehicle") ) neonVehicleCrew(actor); });

/* Damage Threshold, Shield Points (= Temp HP, with their own threshold) and Mishaps. */
const NEON_MISHAPS = [
  [1, 1, "Fire", "A fire breaks out in the engine. A creature that starts its turn in or on the vehicle takes 11 (2d10) Fire damage.", "15 (Dex)", []],
  [2, 4, "Frozen Steering", "The vehicle can’t turn. It automatically fails vehicle Dexterity checks and saves until repaired.", "15 (Str)", [["system.abilities.dex.check.roll.mode", "-1"], ["system.abilities.dex.save.roll.mode", "-1"]]],
  [5, 7, "Power Drain", "The vehicle gains 1 Exhaustion level (−2 to its D20 Tests per level; at 6 it breaks down).", "Repair Parts (DC 15 Int (Technology), 1 hour)", "exhaustion"],
  [8, 10, "Weapon Malfunction", "One of the vehicle’s weapons (random) is disabled until repaired.", "20 (Str)", []],
  [11, 13, "Sharp Veer", "The driver must take an action at the start of each of its turns to hold course, or the vehicle swerves 45° and moves ¼ of its last Speed that way.", "15 (Dex)", []],
  [14, 16, "Buckled Frame", "The vehicle’s Damage Threshold is reduced by 10 until repaired.", "15 (Str)", [["system.attributes.hp.dt", "-10"]]],
  [17, 19, "Damaged Drive", "Disadvantage on vehicle Dexterity checks; riders have Disadvantage on ability checks and attack rolls.", "20 (Dex)", [["system.abilities.dex.check.roll.mode", "-1"]]],
  [20, 20, "Roll Over", "The vehicle rolls, is Prone and stops. Riders inside are Prone and take 11 (2d10) Bludgeoning; riders outside make a DC 20 Str save or are thrown 30 ft and Prone.", "—", "prone"]
];
const neonPendingMishap = new WeakMap();
Hooks.on("dnd5e.preApplyDamage", (actor, amount, updates, options) => {
  if ( actor?.type !== "vehicle" ) return;
  const hp = actor.system.attributes.hp;
  if ( (amount > 0) && hp.dt && (amount < hp.dt) ) {
    ui.notifications?.info(`${actor.name}: ${amount} damage doesn’t beat its Damage Threshold (${hp.dt}).`);
    return false;
  }
  const after = updates["system.attributes.hp.value"] ?? hp.value;
  const loss = hp.value - after;
  const half = Math.floor(hp.max / 2);
  if ( (loss > 0) && (after > 0) && ((hp.mt && (loss >= hp.mt)) || ((hp.value > half) && (after <= half))) ) neonPendingMishap.set(actor, true);
});
Hooks.on("dnd5e.applyDamage", async (actor, amount) => {
  if ( !neonPendingMishap.get(actor) ) return;
  neonPendingMishap.delete(actor);
  if ( !game.users.activeGM?.isSelf && !actor.isOwner ) return;
  const roll = await new Roll("1d20").evaluate();
  const [, , name, text, dc, fx] = NEON_MISHAPS.find(([lo, hi]) => (roll.total >= lo) && (roll.total <= hi));
  await roll.toMessage({ speaker: ChatMessage.getSpeaker({ actor }), flavor: `<strong>${actor.name}: Vehicle Mishap — ${name}</strong><br>${text}<br><em>Repair DC: ${dc}</em>` });
  const data = { name: `Mishap: ${name}`, img: "icons/svg/hazard.svg", type: "base", description: `<p>${text}</p><p>Repair DC: ${dc}. Delete this effect when repaired.</p>`, system: { changes: [] }, flags: { [MODULE_ID]: { mishap: name } } };
  if ( Array.isArray(fx) ) data.system.changes = fx.map(([key, value]) => ({ key, value, type: "add", phase: "initial" }));
  else if ( fx === "prone" ) data.statuses = ["prone"];
  else if ( fx === "exhaustion" ) {
    const level = actor.effects.filter(e => e.getFlag(MODULE_ID, "mishap") === "Power Drain").length + 1;
    data.name = `Vehicle Exhaustion ${level}`;
    data.system.changes = ["str", "dex", "con", "int", "wis", "cha"].flatMap(a => ["check", "save"].map(t => ({ key: `system.abilities.${a}.bonuses.${t}`, value: "-2", type: "add", phase: "initial" })));
    if ( level >= 6 ) await actor.update({ "system.attributes.hp.value": 0 });
  }
  await actor.createEmbeddedDocuments("ActiveEffect", [data]);
});

/* Icon: Extended Set (level 5) restores Iconic Inspiration on a Short Rest; Endless Encore tops it up to 2 on Initiative. */
const neonIconicItem = actor => actor?.items.find(i => i.system.identifier === "iconic-inspiration");
const neonHasFeat = (actor, id) => actor?.items.some(i => i.system.identifier === id);
Hooks.on("dnd5e.restCompleted", (actor, result, config) => {
  if ( (config?.type ?? (result?.longRest ? "long" : "short")) !== "short" || !neonHasFeat(actor, "extended-set") ) return;
  const item = neonIconicItem(actor);
  if ( item?.system.uses.spent ) item.update({ "system.uses.spent": 0 });
});
Hooks.on("dnd5e.rollInitiative", actor => {
  if ( !neonHasFeat(actor, "endless-encore") ) return;
  const item = neonIconicItem(actor);
  const u = item?.system.uses;
  if ( u && (u.value < 2) ) item.update({ "system.uses.spent": Math.max(0, u.spent - (2 - u.value)) });
});

/* Esper: Unbound Psyche gains Kinetic Suspension (Critical Mass) and Psionic Omnipresence (Infinite Psyche); Chronokeeper uses the spellcasting ability for Initiative. */
Hooks.on("createActiveEffect", (effect, options, userId) => {
  const actor = effect.parent;
  if ( (userId !== game.user.id) || (effect.name !== "Unbound Psyche") || !(actor instanceof Actor) ) return;
  const changes = [...(effect.system?.changes ?? effect.changes ?? [])];
  if ( actor.items.some(i => i.system.identifier === "critical-mass") ) {
    changes.push({ key: "system.attributes.movement.fly", value: "60", type: "upgrade", phase: "initial", priority: null });
    changes.push({ key: "system.attributes.movement.hover", value: "true", type: "override", phase: "initial", priority: null });
  }
  if ( actor.items.some(i => i.system.identifier === "infinite-psyche") ) changes.push({ key: "system.attributes.senses.ranges.truesight", value: "30", type: "upgrade", phase: "initial", priority: null });
  if ( changes.length !== (effect.system?.changes ?? effect.changes ?? []).length ) effect.update({ "system.changes": changes });
});
Hooks.on("createItem", (item, options, userId) => {
  if ( (userId !== game.user.id) || (item.system.identifier !== "chronokeeper") || !item.actor ) return;
  const ability = item.actor.system.attributes?.spellcasting || "cha";
  for ( const e of item.effects ) {
    const changes = (e.system?.changes ?? []).map(c => c.key === "system.attributes.init.ability" ? { ...c, value: ability } : c);
    e.update({ "system.changes": changes });
  }
});

/* Juggernaut Eternal: Glorious Presence gives the Surge Damage bonus to an ally that starts its turn within 30 ft, until the start of its next turn. */
async function neonGloriousTurn(combat, current) {
  if ( !game.users.activeGM?.isSelf ) return;
  const combatant = combat.combatants.get(current?.combatantId);
  const token = combatant?.token; const actor = combatant?.actor;
  if ( !token || !actor ) return;
  const old = actor.effects.filter(e => e.getFlag(MODULE_ID, "gloriousSurge")).map(e => e.id);
  if ( old.length ) await actor.deleteEmbeddedDocuments("ActiveEffect", old);
  const scene = token.parent;
  const src = scene?.tokens.find(t => (t !== token) && t.actor && (t.actor !== actor) && (t.disposition === token.disposition)
    && neonAurasOf(t.actor).some(a => a.name === "Glorious Presence") && (neonTokenGap(t, token, scene) <= 30));
  const dmg = src?.actor.system.scale?.juggernaut?.["rage-damage"]?.value ?? 0;
  if ( !dmg ) return;
  await actor.createEmbeddedDocuments("ActiveEffect", [{
    name: "Glorious Presence: Surge Damage", img: src.actor.effects.find(e => e.name === "Glorious Presence")?.img ?? "icons/svg/sun.svg", type: "base",
    system: { changes: ["mwak", "rwak", "msak", "rsak"].map(k => ({ key: `system.bonuses.${k}.damage`, type: "add", value: `+${dmg}`, phase: "initial" })) },
    description: `<p>Started its turn within 30 feet of ${src.name}: +${dmg} to damage rolls until the start of its next turn.</p>`,
    flags: { [MODULE_ID]: { gloriousSurge: src.uuid } }
  }]);
}
Hooks.on("combatTurnChange", (combat, prior, current) => neonGloriousTurn(combat, current));
Hooks.on("combatStart", combat => neonGloriousTurn(combat, { combatantId: combat.combatant?.id }));
Hooks.on("deleteCombat", async combat => {
  if ( !game.users.activeGM?.isSelf ) return;
  for ( const c of combat.combatants ) {
    const ids = c.actor?.effects.filter(e => e.getFlag(MODULE_ID, "gloriousSurge")).map(e => e.id) ?? [];
    if ( ids.length ) await c.actor.deleteEmbeddedDocuments("ActiveEffect", ids);
  }
});

/* Starfighter Shield Points (Temp HP) return to maximum after 1 minute of game time without taking damage. */
Hooks.on("dnd5e.applyDamage", (actor, amount) => {
  if ( (actor?.type !== "vehicle") || !actor.getFlag(MODULE_ID, "shieldMax") || !(amount > 0) ) return;
  if ( game.users.activeGM?.isSelf || (!game.users.activeGM && actor.isOwner) ) actor.setFlag(MODULE_ID, "shieldHitAt", game.time.worldTime);
});
Hooks.on("updateWorldTime", async worldTime => {
  if ( !game.users.activeGM?.isSelf ) return;
  const actors = new Set(game.actors.filter(a => a.type === "vehicle"));
  for ( const scene of game.scenes ) for ( const t of scene.tokens ) if ( !t.actorLink && (t.actor?.type === "vehicle") ) actors.add(t.actor);
  for ( const actor of actors ) {
    const max = Number(actor.getFlag(MODULE_ID, "shieldMax")) || 0;
    const temp = Number(actor.system.attributes.hp.temp) || 0;
    if ( !max || (temp >= max) || (actor.system.attributes.hp.value <= 0) ) continue;
    if ( worldTime - (actor.getFlag(MODULE_ID, "shieldHitAt") ?? -Infinity) < 60 ) continue;
    await actor.update({ "system.attributes.hp.temp": max });
    ChatMessage.create({ speaker: ChatMessage.getSpeaker({ actor }), content: `<p><strong>${actor.name}</strong>: Shield Points restored to ${max} after 1 minute without damage.</p>` });
  }
});

/* Arbiter: only the current balance's Arbiter Spells stay prepared. Balance buttons and Imbue effects shift it. */
async function neonArbiterSync(actor) {
  const aspect = actor?.getFlag(MODULE_ID, "arbiterAspect");
  const feat = actor?.items.find(i => i.system.identifier === "arbiter-spells");
  if ( !aspect || !feat ) return;
  const titles = Object.fromEntries(Object.values(feat.advancement?.byId ?? {}).map(a => [a.id, a.title ?? ""]));
  const updates = [];
  for ( const spell of actor.items.filter(i => i.type === "spell") ) {
    const [fid, aid] = (spell.getFlag("dnd5e", "advancementOrigin") ?? "").split(".");
    if ( (fid !== feat.id) || !titles[aid] ) continue;
    const want = titles[aid].toLowerCase().includes(aspect) ? 2 : 0;
    if ( spell.system.prepared !== want ) updates.push({ _id: spell.id, "system.prepared": want });
  }
  if ( updates.length ) await actor.updateEmbeddedDocuments("Item", updates);
}
async function neonSetArbiterAspect(actor, aspect) {
  if ( !actor?.isOwner ) return;
  if ( actor.getFlag(MODULE_ID, "arbiterAspect") !== aspect ) {
    await actor.setFlag(MODULE_ID, "arbiterAspect", aspect);
    ui.notifications?.info(`${actor.name}: balance shifts to ${aspect === "somber" ? "Somber" : "Vital"}. Only those Arbiter Spells are prepared.`);
  }
  await neonArbiterSync(actor);
}
Hooks.on("dnd5e.postUseActivity", activity => {
  const m = /^Balance: (Somber|Vital)$/.exec(activity?.name ?? "");
  if ( m && (activity.item?.system.identifier === "aspect-of-balance") ) neonSetArbiterAspect(activity.actor, m[1].toLowerCase());
});
Hooks.on("createActiveEffect", (effect, options, userId) => {
  const m = /^Imbued: (Somber|Vital)$/.exec(effect.name ?? "");
  if ( m && (userId === game.user.id) && (effect.parent instanceof Actor) ) neonSetArbiterAspect(effect.parent, m[1].toLowerCase());
});
Hooks.on("createItem", (item, options, userId) => {
  if ( (userId === game.user.id) && (item.type === "spell") && item.actor?.getFlag(MODULE_ID, "arbiterAspect") && item.getFlag("dnd5e", "advancementOrigin") ) neonArbiterSync(item.actor);
});

/* Activities flagged autoSelf apply their effects to the user's own actor when used. */
Hooks.on("dnd5e.postUseActivity", async activity => {
  const actor = activity?.actor;
  if ( !activity?.flags?.[MODULE_ID]?.autoSelf || !actor?.isOwner ) return;
  const ids = new Set(activity.effects.map(e => e._id));
  const data = activity.item.effects.filter(e => ids.has(e.id)).map(e => {
    const o = e.toObject(); delete o._id;
    return Object.assign(o, { transfer: false, disabled: false, origin: activity.item.uuid });
  });
  const old = actor.effects.filter(e => (e.origin === activity.item.uuid) && data.some(d => d.name === e.name)).map(e => e.id);
  if ( old.length ) {
    await actor.deleteEmbeddedDocuments("ActiveEffect", old);
    if ( activity.flags[MODULE_ID].toggle ) return;
  }
  if ( data.length ) await actor.createEmbeddedDocuments("ActiveEffect", data);
});

/* Exomech: entering the exosuit dons the armor built into it, exiting takes it off. */
const neonIsExosuit = item => item.effects.some(e => e.getFlag(MODULE_ID, "exosuit") && !e.disabled);
async function neonExosuitDon(effect, piloting) {
  const actor = effect.parent;
  if ( !(actor instanceof Actor) || (effect.name !== "Piloting Exosuit") ) return;
  const suits = actor.items.filter(neonIsExosuit);
  if ( !suits.length ) return;
  const updates = suits.map(i => ({ _id: i.id, "system.equipped": piloting }));
  const worn = actor.items.filter(i => (i.type === "equipment") && ["light", "medium", "heavy"].includes(i.system.type?.value)
    && i.system.equipped && !suits.includes(i)).map(i => i.id);
  const restore = piloting ? [] : (actor.getFlag(MODULE_ID, "exosuitWorn") ?? []).filter(id => actor.items.has(id));
  for ( const id of piloting ? worn : restore ) updates.push({ _id: id, "system.equipped": !piloting });
  await actor.updateEmbeddedDocuments("Item", updates);
  if ( piloting ) await actor.setFlag(MODULE_ID, "exosuitWorn", worn);
  else await actor.unsetFlag(MODULE_ID, "exosuitWorn");
}
Hooks.on("createActiveEffect", (effect, options, userId) => { if ( userId === game.user.id ) neonExosuitDon(effect, true); });
Hooks.on("deleteActiveEffect", (effect, options, userId) => { if ( userId === game.user.id ) neonExosuitDon(effect, false); });

/* Tracer: Hunter's Mark's die becomes a d8 at Tracer level 13 and a d10 at level 20. */
Hooks.on("dnd5e.preRollDamageV2", config => {
  const item = config.subject?.item;
  if ( (item?.type !== "spell") || (item.system.identifier !== "hunters-mark") ) return;
  const lvl = item.actor?.classes?.tracer?.system.levels ?? 0;
  const die = lvl >= 20 ? "d10" : lvl >= 13 ? "d8" : null;
  if ( !die ) return;
  for ( const r of config.rolls ?? [] ) r.parts = (r.parts ?? []).map(p => String(p).replace(/(\d*)d6\b/g, `$1${die}`));
});

/* Varg Siphoned Vitality: Drain Energy damage gives half as Temporary Hit Points to a creature within 30 feet. */
Hooks.on("dnd5e.rollDamageV2", (rolls, data) => {
  const item = data?.subject?.item, actor = item?.actor;
  if ( !actor || !/drain energy/i.test(item.name) ) return;
  if ( !actor.items.some(i => i.system.identifier === "siphoned-vitality") ) return;
  const half = Math.floor(rolls.reduce((t, r) => t + (r.total ?? 0), 0) / 2);
  const btn = `<button type="button" data-neon-siphon="${half}" data-neon-siphon-src="${actor.uuid}"><i class="fa-solid fa-heart"></i> Give ${half} Temp HP to targeted creature</button>`;
  ChatMessage.implementation.create({ speaker: ChatMessage.getSpeaker({ actor }),
    content: `<p><strong>Siphoned Vitality:</strong> if Drain Energy damaged a creature, one creature of your choice within 30 feet gains ${half} Temporary Hit Points.</p>${btn}` });
});
Hooks.on("renderChatMessageHTML", (msg, html) => {
  html.querySelector("[data-neon-siphon]")?.addEventListener("click", async ev => {
    const amt = Number(ev.currentTarget.dataset.neonSiphon);
    const targets = [...game.user.targets].map(t => t.actor).filter(Boolean);
    if ( !targets.length ) return ui.notifications.warn("Target the creature that gains the Temporary Hit Points first.");
    const src = fromUuidSync(ev.currentTarget.dataset.neonSiphonSrc)?.getActiveTokens?.()[0];
    const far = src ? [...game.user.targets].filter(t => canvas.grid.measurePath([src.center, t.center]).distance > 30) : [];
    if ( far.length ) return ui.notifications.warn(`Siphoned Vitality: ${far.map(t => t.name).join(", ")} is more than 30 feet away.`);
    for ( const a of targets ) if ( (a.system.attributes.hp.temp ?? 0) < amt ) await a.update({ "system.attributes.hp.temp": amt });
  });
});

/* Monomol Edge: on a hit, reroll the weapon's low damage dice once and use the new roll. */
Hooks.on("dnd5e.preRollDamageV2", config => {
  const item = config.subject?.item;
  if ( (item?.type !== "weapon") || !item.effects.some(e => !e.disabled && /monomol edge/i.test(e.name)) ) return;
  const roll = config.rolls?.[0];
  if ( roll?.parts?.length ) roll.parts[0] = String(roll.parts[0]).replace(/(\d*)d(\d+)(?![\dr])/, (m, n, d) => `${n}d${d}r<=${Math.floor(Number(d) / 2)}`);
});

/* Zero Gravity: Floating condition (Disadvantage on weapon attacks), Mag Boots toggle it. */
const NEON_FLOATING = "zero-g-floating";
Hooks.once("setup", () => {
  if ( CONFIG.statusEffects.some(e => e.id === NEON_FLOATING) ) return;
  CONFIG.statusEffects.push({ id: NEON_FLOATING, name: "Floating (Zero-G)", img: `modules/${MODULE_ID}/icons/neon/s-wind-teal.webp`, _id: "neonzerogfloat00",
    description: "<p>Floating in zero gravity. Melee weapon attacks have Disadvantage unless you have a Swim or Fly Speed. Ranged weapon attacks have Disadvantage and automatically miss beyond normal range.</p>" });
});
Hooks.on("dnd5e.preRollAttackV2", config => {
  const activity = config.subject, actor = activity?.actor;
  if ( !actor?.statuses?.has(NEON_FLOATING) || (activity.item?.type !== "weapon") ) return;
  const m = actor.system.attributes.movement ?? {};
  const ranged = activity.attack?.type?.value === "ranged";
  if ( !ranged && ((Number(m.speeds?.fly ?? m.fly) || 0) || (Number(m.speeds?.swim ?? m.swim) || 0)) ) return;
  config.disadvantage = true;
  if ( ranged ) ui.notifications.info("Floating (Zero-G): Disadvantage, and the attack automatically misses beyond the weapon's normal range.");
});
Hooks.on("dnd5e.postUseActivity", activity => {
  const actor = activity?.actor;
  if ( (activity?.item?.system.identifier !== "mag-boots") || !actor?.isOwner ) return;
  const anchoring = actor.statuses.has(NEON_FLOATING);
  actor.toggleStatusEffect(NEON_FLOATING, { active: !anchoring });
  ChatMessage.implementation.create({ speaker: ChatMessage.getSpeaker({ actor }),
    content: `<p><strong>Mag Boots:</strong> ${actor.name} ${anchoring ? "anchors to the metal surface and walks as if in gravity" : "releases and is Floating (Zero-G)"}.</p>` });
});

/* Juggernaut Augmented Intuition: while Surge is active, these skills roll with Strength when it's better (Heroic Alter-Ego adds Deception and Persuasion). */
const NEON_INTUITION_SKILLS = ["acr", "itm", "med", "prc", "ste", "sur"];
function neonIntuitionAbility(actor, config) {
  const skill = config?.skill;
  if ( !skill || config.ability || !actor?.items?.some(i => i.system.identifier === "augmented-intuition") ) return null;
  const surge = actor.effects.filter(e => !e.disabled && e.getFlag(MODULE_ID, "surge"));
  if ( !surge.some(e => e.name === "Surge") ) return null;
  const skills = surge.some(e => e.name === "Heroic Alter-Ego") ? [...NEON_INTUITION_SKILLS, "dec", "per"] : NEON_INTUITION_SKILLS;
  if ( !skills.includes(skill) ) return null;
  const base = actor.system.skills?.[skill]?.ability ?? CONFIG.DND5E.skills[skill]?.ability;
  const mod = a => actor.system.abilities?.[a]?.mod ?? -99;
  return (base !== "str") && (mod("str") > mod(base)) ? "str" : null;
}
Hooks.once("init", () => {
  const proto = CONFIG.Actor.documentClass.prototype, rollSkill = proto.rollSkill;
  proto.rollSkill = function(config = {}, ...args) {
    const ability = neonIntuitionAbility(this, config);
    return rollSkill.call(this, ability ? { ...config, ability } : config, ...args);
  };
});
