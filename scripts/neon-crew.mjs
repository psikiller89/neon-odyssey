// Neon Odyssey: ship Crew Stations panel and Random Space Encounter generator (Playtest 2 starship rules).
const NC = "neon-odyssey";
const esc = s => foundry.utils.escapeHTML(String(s ?? ""));
const ncApi = () => game.modules.get(NC).api ?? {};
const pick = arr => arr[Math.floor(Math.random() * arr.length)];
const unset = k => foundry.data.operators?.ForcedDeletion
  ? { [`flags.${NC}.${k}`]: new foundry.data.operators.ForcedDeletion() } : { [`flags.${NC}.-=${k}`]: null };

/* ---------- Crew stations ---------- */
const STATION_ICON = { controls: "fa-dharmachakra", weapon: "fa-crosshairs", sensors: "fa-satellite-dish", shields: "fa-shield-halved",
  communication: "fa-tower-broadcast", engineering: "fa-screwdriver-wrench", operations: "fa-sliders", intercept: "fa-satellite-dish" };
const SYSTEM_ACTIONS = {
  communication: [["hail", "Hailing"], ["jam", "Jam Comms"], ["malware", "Malware Strike"]],
  engineering: [["repair", "Repair"], ["ion", "Remove Ion Exhaustion"]],
  sensors: [["sweep", "Sensor Mode"], ["search", "Search"], ["scan", "Scan"]],
  shields: [["focus", "Focus Shields"], ["reset", "Reset Shields"]]
};
const ALL_SYSTEMS = ["communication", "engineering", "sensors", "shields"];
// The pilot (Controls) can operate every system; an Operations station uses one of them.
const KIND_SYSTEMS = { controls: ALL_SYSTEMS, operations: ALL_SYSTEMS, communication: ["communication"], engineering: ["engineering"],
  sensors: ["sensors"], shields: ["shields"], intercept: ["communication", "sensors"], weapon: [] };
const stationKey = s => s.name.slugify({ strict: true }) || "station";

/** The ship's crew stations, from the compendium data, or guessed for ships made before v0.8.6. */
export function neonShipStations(actor) {
  const flagged = actor?.getFlag(NC, "stations");
  if ( Array.isArray(flagged) && flagged.length ) {
    return flagged.map(s => ({ ...s, key: stationKey(s), items: (s.items ?? []).filter(id => actor.items.has(id)) }));
  }
  const shields = actor.items.find(i => i.name === "Shields");
  const acts = actor.items.filter(i => i.system.activities?.size && (i !== shields) && (i.name !== "Power Dice"));
  const st = [{ name: "Controls", kind: "controls", items: acts.map(i => i.id) }];
  if ( shields ) st.push({ name: "Shields", kind: "shields", items: [shields.id] });
  return st.map(s => ({ ...s, key: stationKey(s) }));
}

const crewPBPending = new Map();
function neonTokenLevel(scene) {
  const level = (scene === canvas.scene ? canvas.level?.id : null) ?? scene.initialLevel?.id;
  return level ? { level } : {};
}

function neonRestoreCrewPB(actor) {
  const p = crewPBPending.get(actor?.uuid);
  if ( !p ) return;
  crewPBPending.delete(actor.uuid);
  clearTimeout(p.timer);
  if ( actor.getFlag(NC, "crewPB") !== p.pb ) actor.setFlag(NC, "crewPB", p.pb);
}
for ( const hook of ["dnd5e.rollAttack", "dnd5e.rollAttackV2"] ) {
  Hooks.on(hook, (rolls, data) => neonRestoreCrewPB(data?.subject?.actor ?? data?.subject?.item?.actor));
}

class NeonCrewPanel extends foundry.applications.api.ApplicationV2 {
  constructor(actor, options = {}) {
    super({ id: `neon-crew-${actor.uuid.replaceAll(".", "-")}`, ...options });
    this.actor = actor;
  }
  static DEFAULT_OPTIONS = { classes: ["neon-crew"], window: { title: "Crew Stations", icon: "fa-solid fa-users", resizable: true },
    position: { width: 540, height: "auto" } };
  get title() { return `${this.actor.name}: Crew Stations`; }

  get assignments() { return this.actor.getFlag(NC, "crewAssign") ?? {}; }
  get used() { return this.actor.getFlag(NC, "crewUsed") ?? {}; }

  candidates() {
    const out = new Map();
    for ( const a of game.actors.filter(a => (a.type === "character") && (a.hasPlayerOwner || game.user.isGM)) ) out.set(a.uuid, a.name);
    for ( const u of this.actor.system.crew?.value ?? [] ) if ( !out.has(u) ) out.set(u, fromUuidSync(u)?.name ?? u);
    for ( const u of Object.values(this.assignments) ) if ( u && !out.has(u) ) out.set(u, fromUuidSync(u)?.name ?? u);
    return [...out].sort((a, b) => a[1].localeCompare(b[1]));
  }

  async _renderHTML() {
    const actor = this.actor, assign = this.assignments, used = this.used, cands = this.candidates();
    const hasShields = Number(actor.getFlag(NC, "shieldMax")) > 0;
    const mode = actor.getFlag(NC, "sensorMode") ?? "Passive";
    const btn = (act, label, data = {}, icon = "") => `<button type="button" data-act="${act}" ${Object.entries(data).map(([k, v]) => `data-${k}="${esc(v)}"`).join(" ")}>${icon ? `<i class="fa-solid ${icon}"></i> ` : ""}${esc(label)}</button>`;
    const rows = neonShipStations(actor).map(s => {
      const who = assign[s.key] ?? "";
      const usedBy = used[s.key];
      const opts = [`<option value="">— empty —</option>`, ...cands.map(([u, n]) => `<option value="${esc(u)}" ${u === who ? "selected" : ""}>${esc(n)}</option>`)].join("");
      const buttons = [];
      if ( s.kind === "controls" ) buttons.push(btn("helm", "Helm", { station: s.key }, "fa-dharmachakra"));
      for ( const id of s.items ) {
        const item = actor.items.get(id);
        const acts = [...(item?.system.activities ?? [])];
        for ( const a of acts ) buttons.push(btn("use", acts.length > 1 ? `${item.name.split(" (")[0]}: ${a.name}` : item.name.split(" (")[0],
          { station: s.key, item: id, activity: a.id }, a.type === "attack" ? "fa-crosshairs" : ""));
      }
      const systems = (KIND_SYSTEMS[s.kind] ?? []).filter(k => (k !== "shields") || hasShields)
        .flatMap(k => SYSTEM_ACTIONS[k].map(([a, l]) => btn("system", a === "sweep" ? `${l}: ${mode}` : l, { station: s.key, system: a }, STATION_ICON[k])));
      const sysHTML = systems.length ? (s.kind === "controls"
        ? `<details><summary>Systems</summary><div class="neon-crew-buttons">${systems.join("")}</div></details>`
        : `<div class="neon-crew-buttons">${systems.join("")}</div>`) : "";
      return `<fieldset class="neon-crew-station" style="margin:0 0 6px;padding:4px 8px">
        <legend><i class="fa-solid ${STATION_ICON[s.kind] ?? "fa-circle"}"></i> ${esc(s.name)}${usedBy ? ` <em style="opacity:.7">(used by ${esc(fromUuidSync(usedBy)?.name ?? "crew")})</em>` : ""}</legend>
        <select data-act="assign" data-station="${s.key}" style="width:100%;margin-bottom:4px">${opts}</select>
        <div class="neon-crew-buttons">${buttons.join("")}</div>${sysHTML}</fieldset>`;
    }).join("");
    const pilot = actor.getFlag(NC, "driver");
    return `<div style="padding:6px">
      <p style="margin:0 0 6px;font-size:var(--font-size-12)">A ship doesn't act on its own: crew at a station use their turn to operate it. Weapon attacks add the PB of the crew member at the station. The crew member at Controls is the pilot${pilot ? ` (now <strong>${esc(pilot)}</strong>)` : ""}. A used station can't be used by anyone else until the start of that crew member's next turn.</p>
      ${rows}
      <div class="neon-crew-buttons" style="margin-top:4px">${btn("clear", "Clear used stations", {}, "fa-rotate-left")}</div>
      <style>#${this.id} .neon-crew-buttons{display:flex;flex-wrap:wrap;gap:4px}#${this.id} .neon-crew-buttons button{flex:0 1 auto;width:auto;line-height:22px;padding:0 6px}</style>
    </div>`;
  }
  _replaceHTML(result, content) {
    content.innerHTML = result;
    content.querySelectorAll("[data-act]").forEach(el => el.addEventListener(el.tagName === "SELECT" ? "change" : "click", ev => {
      ev.preventDefault();
      this._onAct(el.dataset.act, el.dataset, el.value).catch(err => { console.error(err); ui.notifications.error(err.message); });
    }));
  }

  station(key) { return neonShipStations(this.actor).find(s => s.key === key); }

  async _onAct(act, data, value) {
    const actor = this.actor;
    if ( act === "assign" ) return this.assign(data.station, value);
    if ( act === "clear" ) return actor.update(unset("crewUsed"));
    const s = this.station(data.station);
    const crewUuid = this.assignments[s?.key] ?? "";
    const crew = crewUuid ? await fromUuid(crewUuid) : null;
    const usedBy = this.used[s?.key];
    if ( usedBy && crewUuid && (usedBy !== crewUuid) ) {
      return ui.notifications.warn(`${s.name} was already used by ${fromUuidSync(usedBy)?.name ?? "another crew member"} this round.`);
    }
    if ( act === "helm" ) {
      const token = actor.token ?? actor.getActiveTokens(false, true)[0];
      if ( !token ) return ui.notifications.warn(`Place ${actor.name} on the scene to use the Helm.`);
      ncApi().openHelm?.(token);
    } else if ( act === "use" ) {
      const activity = actor.items.get(data.item)?.system.activities?.get(data.activity);
      if ( !activity ) return;
      const prev = Number(actor.getFlag(NC, "crewPB")) || 0;
      const pb = crew ? (Number(crew.system.attributes?.prof) || 0) : prev;
      if ( pb !== prev ) {
        await actor.setFlag(NC, "crewPB", pb);
        crewPBPending.set(actor.uuid, { pb: prev, timer: setTimeout(() => neonRestoreCrewPB(actor), 120000) });
      }
      const res = await activity.use();
      if ( (activity.type !== "attack") || !res ) neonRestoreCrewPB(actor);
    } else if ( act === "system" ) {
      if ( await this.system(data.system, crew) === false ) return;
    }
    if ( crewUuid ) await actor.setFlag(NC, "crewUsed", { ...this.used, [s.key]: crewUuid });
  }

  async assign(key, uuid) {
    const actor = this.actor, old = this.assignments;
    const assign = { ...old, [key]: uuid || null };
    const ctl = neonShipStations(actor).find(s => s.kind === "controls")?.key;
    const assigned = [assign[ctl], ...Object.entries(assign).filter(([k]) => k !== ctl).map(([, v]) => v)].filter(Boolean);
    const prevAssigned = new Set(Object.values(old).filter(Boolean));
    const others = (actor.system.crew?.value ?? []).filter(u => !prevAssigned.has(u) && !assigned.includes(u));
    const crew = [...new Set([...assigned, ...others])];
    const next = Object.fromEntries(Object.entries(assign).filter(([, v]) => v));
    if ( Object.keys(old).some(k => !next[k]) ) await actor.update(unset("crewAssign"));
    const update = { [`flags.${NC}.crewAssign`]: next };
    if ( foundry.utils.hasProperty(actor.system, "crew.value") ) update["system.crew.value"] = crew;
    await actor.update(update);
  }

  async system(action, crew) {
    const actor = this.actor;
    const by = crew ? ` (${crew.name})` : "";
    const check = (ability, label, extra = {}) => actor.rollAbilityCheck({ ability, ...extra }, {}, { data: { flavor: `${actor.name}${by}: ${label}` } });
    const say = content => ChatMessage.implementation.create({ speaker: ChatMessage.getSpeaker({ actor }), content: `<p>${content}</p>` });
    switch ( action ) {
      case "hail": return say(`<strong>${esc(actor.name)}</strong>${esc(by)} hails: it sends a voice, video, text or data message, or opens a channel with another communication system in range.`);
      case "jam": {
        if ( actor.getFlag(NC, "jamDC") ) { await actor.update(unset("jamDC")); return say(`<strong>${esc(actor.name)}</strong> shuts down its comms jamming field.`); }
        const rolls = await check("cha", "Jam Comms (vehicle Charisma check)");
        const total = rolls?.[0]?.total;
        if ( total == null ) return false;
        await actor.setFlag(NC, "jamDC", total);
        return say(`<strong>${esc(actor.name)}</strong> starts jamming (DC ${total}) in an Emanation equal to its sensor range. Communicators there don't work; a vehicle using its Communication or Sensors station must succeed on a vehicle Charisma or Wisdom save against DC ${total}.`);
      }
      case "malware":
        if ( !(actor.system.abilities?.int?.value > 0) ) { ui.notifications.warn(`${actor.name} has no Intelligence score: Malware Strike needs one.`); return false; }
        return check("int", "Malware Strike (vehicle Intelligence (Computers) check). The target makes a vehicle Intelligence save against the total or has Disadvantage on vehicle checks, attacks or saves (your choice); it repeats the save at the end of each of its turns.");
      case "repair": return check("int", "Repair (vehicle Intelligence check): Mishaps that need an Intelligence check, or Ion Exhaustion");
      case "ion": {
        const ion = Number(actor.getFlag(NC, "ionExhaustion")) || 0;
        if ( !ion ) { ui.notifications.info(`${actor.name} has no Ion Exhaustion.`); return false; }
        const flavor = `${actor.name}${by}: Remove Ion Exhaustion (DC 15 Intelligence (Technology))`;
        const rolls = crew?.system.skills?.tec
          ? await crew.rollSkill({ skill: "tec", target: 15 }, {}, { data: { flavor } })
          : await check("int", "Remove Ion Exhaustion (DC 15 Intelligence (Technology))", { target: 15 });
        const total = rolls?.[0]?.total;
        if ( total == null ) return false;
        if ( total < 15 ) { await say(`<strong>${esc(actor.name)}</strong>: the repair fails, no Ion Exhaustion removed.`); return; }
        const n = Math.min(ion, 1 + Math.floor((total - 15) / 5));
        await ncApi().addShipExhaustion?.(actor, -n, { ion: true });
        return say(`<strong>${esc(actor.name)}</strong>: ${n} Ion Exhaustion level${n > 1 ? "s" : ""} removed.`);
      }
      case "search": return check("wis", `Search with sensors (vehicle Wisdom (Computers) check)${actor.getFlag(NC, "sensorMode") && actor.getFlag(NC, "sensorMode") !== "Passive" ? `, Advantage in the ${actor.getFlag(NC, "sensorMode")} arc` : ""}`);
      case "scan": return check("wis", "Scan (DC 10 vehicle Wisdom (Computers) check with Advantage): one piece of information per success and per 5 over the DC", { target: 10, advantage: true });
      case "sweep": {
        const mode = await foundry.applications.api.DialogV2.wait({ window: { title: `${actor.name}: Sensor Mode` },
          content: "<p>Passive reads the surroundings without signals. Sweep focuses on one fire arc: Advantage on Search there, nothing from the other arcs.</p>",
          buttons: ["Passive", "Front", "Left", "Right", "Rear"].map(a => ({ action: a, label: a === "Passive" ? a : `Sweep ${a}` })) }).catch(() => null);
        if ( !mode ) return false;
        await actor.setFlag(NC, "sensorMode", mode);
        await say(`<strong>${esc(actor.name)}</strong> sensors: ${mode === "Passive" ? "Passive mode" : `Sweep mode on the ${mode} arc`}.`);
        return false;
      }
      case "focus": return ncApi().focusShields?.(actor);
      case "reset": return ncApi().resetShields?.(actor);
    }
  }
}

const neonOpenCrewPanel = actor => {
  actor = actor?.actor ?? actor;
  if ( actor?.type !== "vehicle" ) return ui.notifications.warn("Select a vehicle first.");
  const existing = foundry.applications.instances.get(`neon-crew-${actor.uuid.replaceAll(".", "-")}`);
  return existing ? existing.render({ force: true }) : new NeonCrewPanel(actor).render({ force: true });
};

Hooks.on("updateActor", actor => foundry.applications.instances.get(`neon-crew-${actor.uuid.replaceAll(".", "-")}`)?.render());
Hooks.on("updateItem", item => item.parent && foundry.applications.instances.get(`neon-crew-${item.parent.uuid.replaceAll(".", "-")}`)?.render());

Hooks.on("renderTokenHUD", (hud, html) => {
  const doc = hud.document ?? hud.object?.document;
  if ( (doc?.actor?.type !== "vehicle") || !doc.isOwner ) return;
  const root = html instanceof HTMLElement ? html : html[0];
  const col = root.querySelector(".col.left");
  if ( !col || col.querySelector(".neon-crew-hud") ) return;
  const b = document.createElement("button");
  b.type = "button"; b.className = "control-icon neon-crew-hud"; b.dataset.tooltip = "Crew Stations";
  b.innerHTML = `<i class="fa-solid fa-users" inert></i>`;
  b.addEventListener("click", ev => { ev.preventDefault(); neonOpenCrewPanel(doc.actor); });
  col.append(b);
});

Hooks.on("getHeaderControlsActorSheetV2", (app, controls) => {
  const actor = app.document;
  if ( (actor?.type !== "vehicle") || !actor.isOwner || controls.some(c => c.action === "neonCrewStations") ) return;
  controls.push({ action: "neonCrewStations", icon: "fa-solid fa-users", label: "Crew Stations", ownership: "OWNER", onClick: () => neonOpenCrewPanel(actor) });
});

/* The active GM runs turn automation; with no GM online, the first active owner of the document does. */
const neonRunsFor = doc => {
  const gm = game.users.activeGM;
  if ( gm ) return gm.isSelf;
  const owner = game.users.filter(u => u.active && doc?.testUserPermission?.(u, "OWNER")).sort((a, b) => a.id.localeCompare(b.id))[0];
  return !!owner?.isSelf;
};

/* Start of a creature's turn: the stations it used become free again. */
Hooks.on("combatTurnChange", async (combat, prior, current) => {
  const who = combat.combatants.get(current?.combatantId)?.actor;
  if ( !who ) return;
  const ships = new Set([...combat.combatants.map(c => c.actor), ...game.actors.filter(a => a.type === "vehicle")]);
  for ( const ship of ships ) {
    const used = ship?.getFlag(NC, "crewUsed");
    if ( !used || !neonRunsFor(ship) ) continue;
    const keep = Object.fromEntries(Object.entries(used).filter(([, u]) => (u !== who.uuid) && (u !== who.baseActor?.uuid)));
    if ( Object.keys(keep).length === Object.keys(used).length ) continue;
    await ship.update(unset("crewUsed"));
    if ( Object.keys(keep).length ) await ship.setFlag(NC, "crewUsed", keep);
  }
});

/* ---------- Random Space Encounter (Cosmic Codex: Building Starship Encounters) ---------- */
// Point budget per player starship (Core 1): [Low, Moderate, High]
const SPACE_BUDGET = { Starfighter: [40, 80, 100], Transport: [88, 176, 220] };
const SPACE_DIFFS = ["Low", "Moderate", "High"];

async function neonEnemyShipIndex() {
  const pack = game.packs.get(`${NC}.bestiary`);
  if ( !pack ) return [];
  const index = await pack.getIndex({ fields: [`flags.${NC}.points`, `flags.${NC}.threat`, "img", "type"] });
  return index.filter(e => (e.type === "vehicle") && foundry.utils.getProperty(e, `flags.${NC}.points`)).map(e => ({
    uuid: e.uuid ?? `Compendium.${pack.collection}.Actor.${e._id}`, id: e._id, name: e.name, img: e.img,
    points: Number(foundry.utils.getProperty(e, `flags.${NC}.points`)), threat: foundry.utils.getProperty(e, `flags.${NC}.threat`),
    group: e.name.split(" ")[0] }));
}

function neonPartyShips() {
  return game.actors.filter(a => (a.type === "vehicle") && a.hasPlayerOwner && (a.getFlag(NC, "coreType") || a.getFlag(NC, "powerDice") || a.getFlag(NC, "maxHeat")));
}

export function neonGenerateSpaceEncounter(pool, { starfighters = 4, transports = 0, difficulty = 1, maxCount = 8 } = {}) {
  const budget = (starfighters * SPACE_BUDGET.Starfighter[difficulty]) + (transports * SPACE_BUDGET.Transport[difficulty]);
  let best = { list: [], spent: 0 };
  for ( let attempt = 0; (attempt < 40) && (best.spent < budget); attempt++ ) {
    const list = [];
    let spent = 0, count = 0;
    while ( count < maxCount ) {
      const ok = pool.filter(s => s.points <= budget - spent);
      if ( !ok.length ) break;
      const s = pick(ok);
      const row = list.find(r => r.uuid === s.uuid);
      if ( row ) row.count++; else list.push({ ...s, count: 1 });
      spent += s.points; count++;
    }
    if ( spent > best.spent ) best = { list, spent };
  }
  return { budget, ...best };
}

export async function neonPlaceSpaceEncounter(list, { newScene = true, party = [], combat = true, hidden = false } = {}) {
  let scene = newScene ? null : canvas.scene;
  if ( !scene ) {
    scene = await Scene.implementation.create({ name: "Neon Space Encounter", width: 2400, height: 1400, padding: 0.1,
      backgroundColor: "#0b0b1a", grid: { type: CONST.GRID_TYPES.HEXODDR, size: 100, distance: 500, units: "ft" },
      tokenVision: false, fog: { exploration: false } });
  }
  const pack = game.packs.get(`${NC}.bestiary`);
  const folder = game.folders.find(f => (f.type === "Actor") && (f.name === "Neon Encounters"))
    ?? await Folder.implementation.create({ name: "Neon Encounters", type: "Actor", color: "#c026d3" });
  const d = scene.dimensions, grid = scene.grid;
  const o = grid.getOffset({ x: d.sceneX + grid.sizeX, y: d.sceneY + grid.sizeY });
  const cols = Math.max(8, Math.floor(d.sceneWidth / grid.sizeX)), rows = Math.max(4, Math.floor(d.sceneHeight / grid.sizeY));
  const spot = (k, side) => {
    const perCol = Math.max(1, Math.floor((rows - 2) / 2));
    const i = o.i + 1 + ((k % perCol) * 2), dj = Math.floor(k / perCol) * 2;
    return grid.getTopLeftPoint({ i, j: side ? o.j + cols - 3 - dj : o.j + 2 + dj });
  };
  const docs = [];
  let k = 0;
  for ( const actor of party ) {
    if ( scene.tokens.some(t => t.actorId === actor.id) ) continue;
    const { x, y } = spot(k++, 0);
    docs.push((await actor.getTokenDocument({ x, y, rotation: 90, ...neonTokenLevel(scene) })).toObject());
  }
  k = 0;
  for ( const row of list ) {
    let actor = game.actors.find(a => (a.folder?.id === folder.id) && (a._stats?.compendiumSource === row.uuid));
    actor ??= await game.actors.importFromCompendium(pack, row.id, { folder: folder.id });
    for ( let n = 0; n < row.count; n++ ) {
      const { x, y } = spot(k++, 1);
      docs.push((await actor.getTokenDocument({ x, y, rotation: 270, hidden, ...neonTokenLevel(scene) })).toObject());
    }
  }
  const tokens = await scene.createEmbeddedDocuments("Token", docs);
  if ( newScene || (scene !== canvas.scene) ) await scene.activate();
  if ( combat && tokens.length ) {
    const c = game.combats.find(c => c.scene?.id === scene.id) ?? await Combat.implementation.create({ scene: scene.id, active: true });
    await c.createEmbeddedDocuments("Combatant", tokens.map(t => ({ tokenId: t.id, sceneId: scene.id, actorId: t.actorId, hidden: t.hidden })));
  }
  ui.notifications.info(`Placed ${tokens.length} starships on ${scene.name}.`);
  return tokens;
}

class NeonSpaceEncounter extends foundry.applications.api.ApplicationV2 {
  static DEFAULT_OPTIONS = { id: "neon-space-encounter", window: { title: "Neon Random Space Encounter", icon: "fa-solid fa-meteor", resizable: true },
    position: { width: 520, height: "auto" } };
  constructor(options) {
    super(options);
    const party = neonPartyShips();
    const tr = party.filter(a => a.getFlag(NC, "coreType") === "Transport").length;
    this.enc = { starfighters: party.length ? party.length - tr : 4, transports: tr, difficulty: 1, group: "", newScene: true, includeParty: true,
      combat: true, hidden: false, party: party.map(a => a.id), result: null };
  }
  async _prepareContext() { this.pool ??= await neonEnemyShipIndex(); return {}; }
  async _renderHTML() {
    const s = this.enc, pool = this.pool ?? [];
    const groups = [...new Set(pool.map(p => p.group))].sort();
    const party = neonPartyShips();
    const budget = (s.starfighters * SPACE_BUDGET.Starfighter[s.difficulty]) + (s.transports * SPACE_BUDGET.Transport[s.difficulty]);
    const res = s.result;
    const spent = res ? res.list.reduce((t, r) => t + (r.points * r.count), 0) : 0;
    const chk = (name, label, on) => `<label style="display:flex;gap:4px;align-items:center"><input type="checkbox" name="${name}" ${on ? "checked" : ""}> ${label}</label>`;
    return `<form style="padding:6px;display:flex;flex-direction:column;gap:6px">
      <p style="margin:0;font-size:var(--font-size-12)">Uses the Cosmic Codex point budget (Building Starship Encounters): each player ship adds its budget for the difficulty, then enemy ships are picked at random from the bestiary until the points are spent.</p>
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:4px 8px">
        <label>Player starfighters and mechs <input type="number" name="starfighters" min="0" value="${s.starfighters}"></label>
        <label>Player transports <input type="number" name="transports" min="0" value="${s.transports}"></label>
        <label>Difficulty <select name="difficulty">${SPACE_DIFFS.map((d, i) => `<option value="${i}" ${i === s.difficulty ? "selected" : ""}>${d}</option>`).join("")}</select></label>
        <label>Enemy group <select name="group"><option value="">Any</option>${groups.map(g => `<option ${g === s.group ? "selected" : ""}>${esc(g)}</option>`).join("")}</select></label>
      </div>
      <div><strong>Point budget: ${budget}</strong>${res ? ` · spent ${spent}` : ""}</div>
      ${party.length ? `<fieldset style="padding:2px 6px"><legend>Party ships to place</legend><div style="display:flex;flex-wrap:wrap;gap:2px 10px">${party.map(a => chk(`party-${a.id}`, `${esc(a.name)} (${a.getFlag(NC, "coreType") ?? "Starfighter"})`, s.party.includes(a.id))).join("")}</div></fieldset>` : ""}
      <button type="button" data-act="generate"><i class="fa-solid fa-dice"></i> Generate</button>
      ${res ? `<table style="margin:0"><tr><th></th><th>Enemy ship</th><th>Threat</th><th>Points</th><th>#</th><th></th></tr>${res.list.map((r, i) => `<tr>
        <td><img src="${esc(r.img)}" width="28" height="28" style="border:none"></td><td>${esc(r.name)}</td><td>${esc(r.threat)}</td><td>${r.points}</td><td>${r.count}</td>
        <td style="white-space:nowrap"><a data-act="inc" data-i="${i}"><i class="fa-solid fa-plus"></i></a> <a data-act="dec" data-i="${i}"><i class="fa-solid fa-minus"></i></a></td></tr>`).join("")}</table>
        <div style="display:flex;flex-wrap:wrap;gap:2px 12px">${chk("newScene", "New space scene", s.newScene)}${chk("combat", "Add to combat", s.combat)}${chk("hidden", "Hide enemies", s.hidden)}</div>
        <button type="button" data-act="place"><i class="fa-solid fa-rocket"></i> Place encounter</button>` : ""}
    </form>`;
  }
  _replaceHTML(result, content) {
    content.innerHTML = result;
    const form = content.querySelector("form");
    form.addEventListener("change", () => this._read(form));
    content.querySelectorAll("[data-act]").forEach(el => el.addEventListener("click", ev => {
      ev.preventDefault(); this._read(form); this._onAct(el.dataset.act, Number(el.dataset.i));
    }));
  }
  _read(form) {
    const f = new foundry.applications.ux.FormDataExtended(form).object, s = this.enc;
    s.starfighters = Math.max(0, Number(f.starfighters) || 0); s.transports = Math.max(0, Number(f.transports) || 0);
    s.difficulty = Number(f.difficulty) || 0; s.group = f.group || "";
    for ( const k of ["newScene", "combat", "hidden"] ) if ( k in f ) s[k] = !!f[k];
    s.party = neonPartyShips().filter(a => f[`party-${a.id}`]).map(a => a.id);
  }
  async _onAct(act, i) {
    const s = this.enc;
    if ( act === "generate" ) {
      const pool = (this.pool ?? []).filter(p => !s.group || (p.group === s.group));
      if ( !pool.length ) return ui.notifications.warn("No enemy starships found in the Neon Odyssey bestiary.");
      s.result = neonGenerateSpaceEncounter(pool, s);
      if ( !s.result.list.length ) ui.notifications.warn("The budget is too small for any enemy ship in that group.");
    } else if ( act === "inc" ) s.result.list[i].count++;
    else if ( act === "dec" ) { if ( --s.result.list[i].count <= 0 ) s.result.list.splice(i, 1); }
    else if ( act === "place" ) {
      const party = s.party.map(id => game.actors.get(id)).filter(Boolean);
      await neonPlaceSpaceEncounter(s.result?.list ?? [], { newScene: s.newScene, party, combat: s.combat, hidden: s.hidden });
      return this.close();
    }
    this.render();
  }
}

const neonOpenSpaceEncounter = () => new NeonSpaceEncounter().render({ force: true });

Hooks.on("getSceneControlButtons", controls => {
  const tools = game.user.isGM && controls.tokens?.tools;
  if ( !tools ) return;
  tools.neonSpaceEncounter = { name: "neonSpaceEncounter", title: "Neon Random Space Encounter", icon: "fa-solid fa-meteor", order: 104,
    button: true, visible: true, onChange: () => neonOpenSpaceEncounter() };
});

Hooks.once("init", () => {
  const mod = game.modules.get(NC);
  mod.api = { ...(mod.api ?? {}), openCrewPanel: neonOpenCrewPanel, CrewPanel: NeonCrewPanel, shipStations: neonShipStations,
    spaceEncounter: neonOpenSpaceEncounter, SpaceEncounter: NeonSpaceEncounter, generateSpaceEncounter: neonGenerateSpaceEncounter,
    placeSpaceEncounter: neonPlaceSpaceEncounter, enemyShipIndex: neonEnemyShipIndex };
});
