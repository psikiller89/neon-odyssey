// Neon Odyssey starship combat: Helm (hex movement, facing, maneuvers and stunts) and Focus/Reset Shields.
const NEON_SHIP = "neon-odyssey";
const HEX_FT = 500;

const neonShipHexes = actor => { const m = actor?.system.attributes.movement; return Math.floor((Number(m?.speeds?.fly ?? m?.fly) || 0) / HEX_FT); };
const neonIsShip = actor => (actor?.type === "vehicle") && (neonShipHexes(actor) > 0);
const normDeg = a => ((a % 360) + 360) % 360;
const degDiff = (a, b) => Math.abs(((a - b + 540) % 360) - 180);
const unsetFlag = k => foundry.data.operators?.ForcedDeletion
  ? { [`flags.${NEON_SHIP}.${k}`]: new foundry.data.operators.ForcedDeletion() } : { [`flags.${NEON_SHIP}.-=${k}`]: null };

/* ---------- Shields station: Focus Shields / Reset Shields ---------- */
function neonTokenLevel(scene) {
  const level = (scene === canvas.scene ? canvas.level?.id : null) ?? scene.initialLevel?.id;
  return level ? { level } : {};
}

async function neonFocusShields(actor) {
  const max = Number(actor.getFlag(NEON_SHIP, "shieldMax")) || 0;
  if ( !max ) return ui.notifications.warn(`${actor.name} has no shields.`);
  if ( actor.getFlag(NEON_SHIP, "shieldFocus") ) return ui.notifications.warn(`${actor.name}'s shields are already focused. Reset them first.`);
  const arc = await foundry.applications.api.DialogV2.wait({
    window: { title: `${actor.name}: Focus Shields` }, content: "<p>Focus the shields on which fire arc?</p>",
    buttons: ["Front", "Left", "Right", "Rear"].map(a => ({ action: a, label: a }))
  }).catch(() => null);
  if ( !arc ) return;
  const temp = Number(actor.system.attributes.hp.temp) || 0;
  await actor.update({ "system.attributes.hp.temp": temp * 2, [`flags.${NEON_SHIP}.shieldMax`]: max * 2,
    [`flags.${NEON_SHIP}.shieldBase`]: max, [`flags.${NEON_SHIP}.shieldFocus`]: arc });
  ChatMessage.implementation.create({ speaker: ChatMessage.getSpeaker({ actor }), content: `<p><strong>${actor.name}</strong> focuses its shields on the <strong>${arc}</strong> arc: ${temp * 2}/${max * 2} Shield Points. Damage from the other three arcs goes straight to Hit Points (remove the Temp HP by hand for those hits).</p>` });
}
async function neonResetShields(actor) {
  if ( !actor.getFlag(NEON_SHIP, "shieldFocus") ) return ui.notifications.info(`${actor.name}'s shields already cover all arcs.`);
  const base = Number(actor.getFlag(NEON_SHIP, "shieldBase")) || Math.floor((Number(actor.getFlag(NEON_SHIP, "shieldMax")) || 0) / 2);
  const temp = Math.floor((Number(actor.system.attributes.hp.temp) || 0) / 2);
  await actor.update({ "system.attributes.hp.temp": Math.min(temp, base), [`flags.${NEON_SHIP}.shieldMax`]: base, ...unsetFlag("shieldFocus"), ...unsetFlag("shieldBase") });
  ChatMessage.implementation.create({ speaker: ChatMessage.getSpeaker({ actor }), content: `<p><strong>${actor.name}</strong> resets its shields to cover all arcs: ${Math.min(temp, base)}/${base} Shield Points.</p>` });
}
Hooks.on("dnd5e.postUseActivity", activity => {
  const mode = activity?.flags?.[NEON_SHIP]?.shields;
  const actor = activity?.actor;
  if ( !mode || !actor?.isOwner ) return;
  if ( mode === "focus" ) neonFocusShields(actor); else if ( mode === "reset" ) neonResetShields(actor);
});

/* ---------- Helm ---------- */
function neonHelmDirs(tokenDoc) {
  const grid = canvas.grid;
  // Foundry 14 updates derived token data after the update hooks; _source holds the final values.
  const src = tokenDoc._source ?? tokenDoc;
  const center = { x: src.x + (src.width * grid.sizeX) / 2, y: src.y + (src.height * grid.sizeY) / 2 };
  const off = grid.getOffset(center);
  const c = grid.getCenterPoint(off);
  const dirs = grid.getAdjacentOffsets(off).map(o => {
    const p = grid.getCenterPoint(o);
    return { dx: p.x - c.x, dy: p.y - c.y, ang: normDeg(Math.toDegrees(Math.atan2(p.y - c.y, p.x - c.x))) };
  }).sort((a, b) => a.ang - b.ang);
  const facing = normDeg((src.rotation ?? 0) - 90);
  let idx = 0;
  dirs.forEach((d, i) => { if ( degDiff(d.ang, facing) < degDiff(dirs[idx].ang, facing) ) idx = i; });
  return { dirs, idx, at: k => dirs[((idx + k) % dirs.length + dirs.length) % dirs.length] };
}
const neonHelmState = t => foundry.utils.mergeObject({ moved: 0, last: 0, forward: 0, slipReady: true, dash: false, stunt: false, freeTurns: 0, pivot: false, reverse: false, stunts: 0, pdSpent: false, log: [] }, t.getFlag(NEON_SHIP, "helm") ?? {}, { inplace: false });

const neonShipExhaustion = a => Number(a?.getFlag(NEON_SHIP, "exhaustion")) || 0;

/* Vehicle Exhaustion (Handbook p. 227): stored in flags, shown as an effect with the d20 penalty on vehicle checks and saves. */
async function neonShipAddExhaustion(actor, n, { ion = true } = {}) {
  const total = Math.clamp(neonShipExhaustion(actor) + n, 0, 6);
  const ionLv = Math.clamp((Number(actor.getFlag(NEON_SHIP, "ionExhaustion")) || 0) + (ion ? n : 0), 0, total);
  await actor.update({ [`flags.${NEON_SHIP}.exhaustion`]: total, [`flags.${NEON_SHIP}.ionExhaustion`]: ionLv });
  const existing = actor.effects.find(e => e.getFlag(NEON_SHIP, "shipExhaustion"));
  if ( !total ) { await existing?.delete(); return total; }
  const changes = Object.keys(CONFIG.DND5E.abilities).flatMap(ab => ["check", "save"].map(k => (
    { key: `system.abilities.${ab}.bonuses.${k}`, type: "add", value: `${-2 * total}`, phase: "initial" })));
  const data = { name: `Vehicle Exhaustion ${total}${ionLv ? ` (Ion ${ionLv})` : ""}`, img: `systems/dnd5e/icons/svg/statuses/exhaustion-${total}.svg`,
    statuses: ["neonShipExhaustion"], changes, flags: { [NEON_SHIP]: { shipExhaustion: true } },
    description: `<p>−${2 * total} to D20 Tests made using the vehicle's stations or ability scores. Ion levels: ${ionLv}.</p>` };
  if ( existing ) await existing.update(data);
  else await actor.createEmbeddedDocuments("ActiveEffect", [data]);
  if ( total >= 6 ) ChatMessage.implementation.create({ speaker: ChatMessage.getSpeaker({ actor }), content: `<p><strong>${actor.name}</strong> reaches 6 Exhaustion levels and ${ionLv ? "shuts down until at least one level is removed" : "breaks down (0 Hit Points)"}.</p>` });
  if ( (total >= 6) && !ionLv ) await actor.update({ "system.attributes.hp.value": 0 });
  return total;
}

/* The active GM runs turn automation; with no GM online, the first active owner of the document does. */
const neonRunsFor = doc => {
  const gm = game.users.activeGM;
  if ( gm ) return gm.isSelf;
  const owner = game.users.filter(u => u.active && doc?.testUserPermission?.(u, "OWNER")).sort((a, b) => a.id.localeCompare(b.id))[0];
  return !!owner?.isSelf;
};

class NeonHelm extends foundry.applications.api.ApplicationV2 {
  constructor(tokenDoc, options = {}) {
    super({ id: `neon-helm-${tokenDoc.id}`, ...options });
    this.token = tokenDoc;
    const refresh = foundry.utils.debounce(() => this.rendered && this.render(), 150);
    this._hook = Hooks.on("updateToken", doc => {
      if ( doc.uuid !== this.token.uuid ) return;
      this.token = doc;
      refresh();
    });
    this._refreshHook = Hooks.on("refreshToken", t => { if ( t.document?.uuid === this.token.uuid ) refresh(); });
  }
  static DEFAULT_OPTIONS = { classes: ["neon-gm-tool", "neon-helm"], window: { title: "Helm", icon: "fa-solid fa-dharmachakra" }, position: { width: 380, height: "auto" } };
  get title() { return `Helm: ${this.token.name}`; }
  get actor() { return this.token.actor; }
  get helm() { return neonHelmState(this.token); }
  get speed() {
    const ex = neonShipExhaustion(this.actor);
    return Math.max(0, neonShipHexes(this.actor) - ex) * (this.helm.dash ? 2 : 1);
  }
  async _close(options) { Hooks.off("updateToken", this._hook); Hooks.off("refreshToken", this._refreshHook); return super._close?.(options); }
  async close(options) { Hooks.off("updateToken", this._hook); Hooks.off("refreshToken", this._refreshHook); return super.close(options); }

  async _renderHTML() {
    const s = this.helm, speed = this.speed, left = speed - s.moved;
    const { at } = neonHelmDirs(this.token);
    const facing = ["E", "SE", "S", "SW", "W", "NW", "N", "NE"][Math.round(normDeg(at(0).ang) / 45) % 8];
    const shield = this.actor.getFlag(NEON_SHIP, "shieldFocus");
    const btn = (act, label, title, dis = false) => `<button type="button" data-act="${act}" title="${title}" ${dis ? "disabled" : ""}>${label}</button>`;
    const noFwd = s.reverse || s.pivot;
    const stuntOut = (s.stunts ?? 0) >= (s.dash ? 2 : 1);
    return `<div class="neon-helm-body" style="display:flex;flex-direction:column;gap:6px">
      <p style="margin:0"><b>Speed</b> ${speed} hexes${s.dash ? " (Dash)" : ""} · <b>Used</b> ${s.moved} · <b>Left</b> ${left}<br>
      <b>Facing</b> ${facing} · <b>Last turn</b> ${s.last} hexes${shield ? ` · <b>Shields</b> ${shield}` : ""}${s.freeTurns ? ` · <b>Free turns</b> ${s.freeTurns}` : ""}</p>
      <fieldset><legend>Simple Maneuvers</legend><div style="display:grid;grid-template-columns:repeat(3,1fr);gap:4px">
        ${btn("slipL", "↖ Side Slip", "Move diagonally forward-left 1 hex (2 hexes of movement). Needs 1 hex forward first.", noFwd || left < 2 || !s.slipReady || !s.forward)}
        ${btn("fwd", "▲ Forward", "Move forward 1 hex.", noFwd || left < 1)}
        ${btn("slipR", "Side Slip ↗", "Move diagonally forward-right 1 hex (2 hexes of movement). Needs 1 hex forward first.", noFwd || left < 2 || !s.slipReady || !s.forward)}
        ${btn("turnL", "⟲ Turn Left", "Turn 60° (1 hex of movement, after moving at least 1 hex forward).", !(s.pivot || s.freeTurns || (s.forward && left >= 1)))}
        ${btn("momentum", `⏩ Keep Course (${s.last})`, "Continue the same number of hexes as last turn.", noFwd || !s.last || s.moved || left < s.last)}
        ${btn("turnR", "Turn Right ⟳", "Turn 60° (1 hex of movement, after moving at least 1 hex forward).", !(s.pivot || s.freeTurns || (s.forward && left >= 1)))}
        ${btn("drift", "✥ Drift", "Moved no more than 1 hex last turn: spend all movement to move 1 hex in any direction and face any direction.", s.moved > 0 || s.last > 1)}
        ${btn("pivot", "◎ Pivot", "Spend all movement to face any direction.", s.moved > 0)}
        ${btn("loop", "∞ Loop", "12 hexes: end 2 hexes behind your start, same facing.", noFwd || left < 12)}
      </div></fieldset>
      <fieldset><legend>Stunts (vehicle Dexterity check, one per move, two with Dash)</legend><div style="display:grid;grid-template-columns:repeat(3,1fr);gap:4px">
        ${btn("tightTurn", "Tight Turn", "Free turn in place: DC 10 for 60°, 15 for 120°, 20 for 180°.", stuntOut)}
        ${btn("wingover", "Wingover (DC 20)", "End 1 hex behind, facing the opposite way, free.", stuntOut)}
        ${btn("hardLoop", "Hard Loop (DC 25)", "End 1 hex behind, same facing, free.", stuntOut)}
        ${btn("pursuit", "Pursuit", "Vehicle Dexterity check; the target makes a vehicle Dexterity save against your total.", stuntOut)}
        ${btn("skim", "Skimming Run", "DC 15 Gargantuan, 20 Huge, 25 Large target. Fail by 5 or more: crash.", stuntOut)}
        ${btn("landing", "Risky Docking (DC 15)", "Land or dock above 1 hex Speed or in complex conditions. Fail by 5 or more: crash.", stuntOut)}
        ${btn("ram", "Ram", "Fly Speed 4+ hexes: move into the target's hex; the target makes a vehicle Dexterity save against your check.", stuntOut || neonShipHexes(this.actor) < 4)}
      </div></fieldset>
      <div style="display:flex;gap:4px">${btn("dash", s.dash ? "Dash ✓" : "Dash", "The pilot's action: double Speed this turn.", s.dash)}${btn("undo", "Undo", "Undo the last helm move.", !s.log.length)}${btn("newTurn", "New Turn", "Start a new turn (done automatically in combat).")}</div>
      <p class="hint" style="margin:0">1 hex = 500 ft in atmosphere, 1,500 ft in space. Starship rules are from Neon Odyssey Playtest 2 (v0.2.0).</p>
    </div>`;
  }

  _replaceHTML(result, content) {
    content.innerHTML = result;
    content.querySelectorAll("button[data-act]").forEach(b => b.addEventListener("click", ev => { ev.preventDefault(); this._act(b.dataset.act); }));
  }

  async _save(s, update = {}, entry = null) {
    if ( entry ) s.log = [...s.log.slice(-19), { x: this.token._source.x, y: this.token._source.y, rotation: this.token._source.rotation, prev: foundry.utils.deepClone({ ...entry, log: [] }) }];
    await this.token.update({ ...update, [`flags.${NEON_SHIP}.helm`]: s });
  }
  async _move(s, dir, { cost = 1, face = null, forward = false } = {}) {
    const upd = { x: this.token._source.x + Math.round(dir.dx), y: this.token._source.y + Math.round(dir.dy) };
    if ( face ) upd.rotation = normDeg(face.ang + 90);
    const snap = foundry.utils.deepClone(s);
    s.moved += cost;
    if ( forward ) { s.forward += 1; s.slipReady = true; }
    await this._save(s, upd, snap);
  }
  async _check(dc, label) {
    const rolls = await this.actor.rollAbilityCheck({ ability: "dex", target: dc }, {}, { data: { flavor: `${this.token.name}: ${label}${dc ? ` (DC ${dc})` : ""}` } });
    return rolls?.[0]?.total ?? null;
  }
  async _act(act) {
    const s = this.helm, h = neonHelmDirs(this.token), snap = () => foundry.utils.deepClone(s);
    switch ( act ) {
      case "fwd": return this._move(s, h.at(0), { forward: true, face: h.at(0) });
      case "momentum": {
        const n = Math.min(s.last, this.speed - s.moved); if ( n < 1 ) return;
        const d = h.at(0);
        await this._move(s, { dx: d.dx * n, dy: d.dy * n }, { cost: n, face: d, forward: true });
        const t = this.helm; t.forward = s.forward - 1 + n; return this._save(t);
      }
      case "slipL": case "slipR": {
        const k = act === "slipL" ? -1 : 1;
        const n = h.dirs.length === 6 ? k : k;
        await this._move(s, h.at(n), { cost: 2 });
        const t = this.helm; t.slipReady = false; t.forward = 0; return this._save(t);
      }
      case "turnL": case "turnR": {
        const step = h.dirs.length === 8 ? 2 : 1;
        const face = h.at(act === "turnL" ? -step : step);
        const old = snap();
        if ( s.pivot ) {} else if ( s.freeTurns ) s.freeTurns--; else s.moved += 1;
        return this._save(s, { rotation: normDeg(face.ang + 90) }, old);
      }
      case "drift": { const old = snap(); s.pivot = true; s.moved = this.speed; await this._chat(`${this.token.name} drifts: move it 1 hex in any direction and turn it to face any direction.`); return this._save(s, {}, old); }
      case "reverse": { const old = snap(); s.reverse = true; s.moved = this.speed; return this._save(s, { x: this.token._source.x - Math.round(h.at(0).dx), y: this.token._source.y - Math.round(h.at(0).dy) }, old); }
      case "pivot": { const old = snap(); s.pivot = true; s.moved = this.speed; return this._save(s, {}, old); }
      case "loop": { const back = h.at(h.dirs.length / 2); return this._move(s, { dx: back.dx * 2, dy: back.dy * 2 }, { cost: 12 }); }
      case "dash": { const old = snap(); s.dash = true; return this._save(s, {}, old); }
      case "newTurn": return this._save({ ...neonHelmState({ getFlag: () => null }), last: s.moved, pdSpent: s.pdSpent });
      case "undo": {
        const e = s.log.at(-1); if ( !e ) return;
        await this.token.update({ x: e.x, y: e.y, rotation: e.rotation, [`flags.${NEON_SHIP}.helm`]: { ...e.prev, log: s.log.slice(0, -1) } });
        await this.token.object?.movementAnimationPromise;
        return this.render();
      }
      case "tightTurn": {
        const tot = await this._check(null, "Tight Turn"); if ( tot === null ) return;
        const faces = tot >= 20 ? 3 : tot >= 15 ? 2 : tot >= 10 ? 1 : 0;
        const old = snap(); s.stunts = (s.stunts ?? 0) + 1; s.freeTurns += faces * (h.dirs.length === 8 ? 1 : 1);
        await this._save(s, {}, old);
        return this._chat(`Tight Turn: ${tot} — ${faces ? `can turn up to ${faces * 60}° in place for free` : "failed, no free turn"}.`);
      }
      case "wingover": case "hardLoop": {
        const dc = act === "wingover" ? 20 : 25;
        const tot = await this._check(dc, act === "wingover" ? "Wingover" : "Hard Loop"); if ( tot === null ) return;
        const old = snap(); s.stunts = (s.stunts ?? 0) + 1;
        if ( tot < dc ) { await this._save(s, {}, old); return this._chat(`${act === "wingover" ? "Wingover" : "Hard Loop"} failed (${tot}).`); }
        const back = h.at(h.dirs.length / 2);
        const upd = { x: this.token._source.x + Math.round(back.dx), y: this.token._source.y + Math.round(back.dy) };
        if ( act === "wingover" ) upd.rotation = normDeg(back.ang + 90);
        return this._save(s, upd, old);
      }
      case "pursuit": case "skim": case "landing": case "ram": {
        let dc = act === "landing" ? 15 : null, label = { pursuit: "Pursuit", skim: "Skimming Run", landing: "Risky Docking", ram: "Ram" }[act];
        if ( act === "skim" ) {
          dc = await foundry.applications.api.DialogV2.wait({ window: { title: "Skimming Run" }, content: "<p>Target size (starship scale)?</p>",
            buttons: [["Gargantuan", 15], ["Huge", 20], ["Large", 25]].map(([l, v]) => ({ action: String(v), label: `${l} (DC ${v})` })) }).catch(() => null);
          if ( !dc ) return; dc = Number(dc);
        }
        const tot = await this._check(dc, label); if ( tot === null ) return;
        const old = snap(); s.stunts = (s.stunts ?? 0) + 1; await this._save(s, {}, old);
        if ( act === "pursuit" ) return this._chat(`Pursuit: the target makes a DC ${tot} vehicle Dexterity saving throw. On a failure, ${this.token.name} is in pursuit: it moves with the target and can use a Reaction to fire one front weapon at it.`);
        if ( act === "ram" ) return this._chat(`Ram: the target makes a DC ${tot} vehicle Dexterity saving throw. On a failure, ${this.token.name} crashes into it. On a success, ${this.token.name} keeps moving past it or returns to its last hex.`);
        if ( tot <= dc - 5 ) return this._chat(`${label} failed by more than 5 (${tot}): ${this.token.name} crashes!`);
        if ( act === "skim" && tot >= dc ) return this._chat(`Skimming Run (${tot}): until the end of ${this.token.name}'s next turn it is off sensors and the target's weapons can't target it.`);
      }
    }
  }
  _chat(text) { return ChatMessage.implementation.create({ speaker: ChatMessage.getSpeaker({ token: this.token }), content: `<p>${text}</p>` }); }
}

const neonOpenHelm = tokenDoc => {
  if ( !tokenDoc ) return ui.notifications.warn("Select a starship token first.");
  if ( !neonIsShip(tokenDoc.actor) ) return ui.notifications.warn(`${tokenDoc.name} doesn't move in hexes.`);
  const existing = foundry.applications.instances.get(`neon-helm-${tokenDoc.id}`);
  return existing ? existing.render({ force: true }) : new NeonHelm(tokenDoc).render({ force: true });
};

Hooks.on("renderTokenHUD", (hud, html) => {
  const doc = hud.document ?? hud.object?.document;
  if ( !neonIsShip(doc?.actor) || !doc.isOwner ) return;
  const root = html instanceof HTMLElement ? html : html[0];
  const col = root.querySelector(".col.left");
  if ( !col || col.querySelector(".neon-helm-hud") ) return;
  const b = document.createElement("button");
  b.type = "button"; b.className = "control-icon neon-helm-hud"; b.dataset.tooltip = "Helm";
  b.innerHTML = `<i class="fa-solid fa-dharmachakra" inert></i>`;
  b.addEventListener("click", ev => { ev.preventDefault(); neonOpenHelm(doc); });
  col.append(b);
});

/* New turn in combat: momentum is the hexes moved last turn. */
Hooks.on("combatTurnChange", async (combat, prior, current) => {
  const t = combat.combatants.get(current?.combatantId)?.token;
  if ( !t || !neonIsShip(t.actor) || !neonRunsFor(t.actor) ) return;
  const s = neonHelmState(t);
  await t.update({ [`flags.${NEON_SHIP}.helm`]: { ...neonHelmState({ getFlag: () => null }), last: s.moved } });
  const pd = t.actor.items.find(i => i.name === "Power Dice"), heat = t.actor.getFlag(NEON_SHIP, "maxHeat");
  if ( pd?.system.uses?.spent > 0 && !heat ) {
    const auto = !s.pdSpent, r = auto ? null : await new Roll("1d6").evaluate();
    if ( auto || r.total >= 5 ) await pd.update({ "system.uses.spent": pd.system.uses.spent - 1 });
    ChatMessage.implementation.create({ speaker: ChatMessage.getSpeaker({ token: t }), whisper: ChatMessage.getWhisperRecipients("GM").map(u => u.id), content: `<p><strong>${t.name}</strong> Power Dice: ${auto || r.total >= 5 ? "regains 1 die" : "no die regained"}${r ? ` (d6: ${r.total})` : ""}.</p>` });
  } else if ( heat && pd?.system.uses?.spent > 0 ) {
    const auto = !s.pdSpent, r = auto ? { total: 6 } : await new Roll("1d6").evaluate();
    if ( r.total >= 5 ) await pd.update({ "system.uses.spent": pd.system.uses.spent - 1 });
    ChatMessage.implementation.create({ speaker: ChatMessage.getSpeaker({ token: t }), whisper: ChatMessage.getWhisperRecipients("GM").map(u => u.id), content: `<p><strong>${t.name}</strong> Heat: ${r.total >= 5 ? "vents 1 Heat" : "no Heat vented"}${auto ? "" : ` (d6: ${r.total})`}.</p>` });
  }
  if ( s.moved && !s.reverse && !s.pivot ) ChatMessage.implementation.create({ speaker: ChatMessage.getSpeaker({ token: t }), whisper: ChatMessage.getWhisperRecipients("GM").map(u => u.id), content: `<p><strong>${t.name}</strong> keeps moving ${s.moved} hexes forward unless its pilot changes course (Helm → Keep Course).</p>` });
});

Hooks.once("init", () => {
  const mod = game.modules.get(NEON_SHIP);
  mod.api = { ...(mod.api ?? {}), openHelm: neonOpenHelm, Helm: NeonHelm, focusShields: neonFocusShields, resetShields: neonResetShields, shipExhaustion: neonShipExhaustion, addShipExhaustion: neonShipAddExhaustion };
});

/* Mechs: Power Dice track Heat. At Max Heat an option still works (one die only) and adds 1 Ion Exhaustion level at the end of the turn. */
Hooks.on("dnd5e.preUseActivity", (activity, usage) => {
  const item = activity.item, actor = item?.actor;
  if ( (item?.name !== "Power Dice") || !actor?.getFlag(NEON_SHIP, "maxHeat") ) return;
  const u = item.system.uses;
  if ( (u.spent ?? 0) < (u.max ?? 0) ) return;
  usage.consume = { ...(typeof usage.consume === "object" ? usage.consume : {}), resources: false };
  usage.scaling = 0;
  const inCombat = game.combat?.started && game.combat.combatants.some(c => c.actor === actor);
  if ( inCombat ) actor.setFlag(NEON_SHIP, "heatPending", (Number(actor.getFlag(NEON_SHIP, "heatPending")) || 0) + 1);
  else neonShipAddExhaustion(actor, 1);
  ChatMessage.implementation.create({ speaker: ChatMessage.getSpeaker({ actor }), content: `<p><strong>${actor.name}</strong> is at Max Heat: it generates only one Power Die and gains 1 level of Ion Exhaustion${inCombat ? " at the end of this turn" : ""}.</p>` });
});

/* Power Dice used: remember it so the start-of-turn regain/vent roll isn't automatic. */
Hooks.on("dnd5e.postUseActivity", activity => {
  const actor = activity?.actor;
  if ( (activity?.item?.name !== "Power Dice") || !actor?.isOwner ) return;
  for ( const t of actor.getActiveTokens(false, true) ) t.update({ [`flags.${NEON_SHIP}.helm.pdSpent`]: true });
});

/* End of a turn: apply Ion Exhaustion from overheating. */
Hooks.on("combatTurnChange", async combat => {
  for ( const c of combat.combatants ) {
    const a = c.actor, n = Number(a?.getFlag(NEON_SHIP, "heatPending")) || 0;
    if ( !n || !neonRunsFor(a) ) continue;
    await a.update(unsetFlag("heatPending"));
    await neonShipAddExhaustion(a, n);
    ChatMessage.implementation.create({ speaker: ChatMessage.getSpeaker({ actor: a }), content: `<p><strong>${a.name}</strong> overheated: +${n} Ion Exhaustion level${n > 1 ? "s" : ""}.</p>` });
  }
});

/* ---------- Starship Test Scene: hex scene with 2 player ships, 2 enemy ships and a checklist ---------- */
const NEON_TEST_SHIPS = [["Interceptor", 3, 3, 90], ["Duelist", 6, 3, 90], ["Bloodfleet Cutter", 3, 12, 270], ["Cavalon Sword", 6, 12, 270]];
const NEON_TEST_CHECKLIST = `<h2>Starship Test Checklist</h2>
<p>Select a ship token, right-click it and click the ship-wheel <strong>Helm</strong> button. Hover any Helm button to see its rule.</p>
<ol>
<li><strong>Movement:</strong> on the Interceptor, click Forward 3 times, then Turn Left, Side Slip and Undo. Used and Left should change, and the token should move and turn.</li>
<li><strong>Stunts:</strong> click Dash, then Wingover and Tight Turn. Each rolls a Dexterity check. After 2 stunts the stunt buttons should be greyed out.</li>
<li><strong>Combat turns:</strong> select all 4 tokens, add them to combat and start it. On each ship's turn the Helm resets, Keep Course shows last turn's hexes and the GM gets a whisper.</li>
<li><strong>Drift and Pivot:</strong> on a turn after moving 0 or 1 hex, Drift should be available. Pivot is only available before moving.</li>
<li><strong>Ram:</strong> with the Bloodfleet Cutter targeted, Ram should be available on the Interceptor (Fly 4+ hexes).</li>
<li><strong>Weapons:</strong> target an enemy and use the Interceptor's Burst Cannon and Flare Missile from its sheet. Each should roll an attack and damage.</li>
<li><strong>Shields:</strong> apply damage to a ship. Shield Points (Temporary HP) go first. Try Focus Shields and Reset Shields.</li>
<li><strong>Power Dice:</strong> on the Interceptor, use Boost Engines or Raise Shields. At its next turn in combat, the GM whisper shows the roll to regain a die.</li>
<li><strong>Mech Heat:</strong> in combat, on the Duelist, use Power Dice options until it reaches Max Heat. The next use should post a Max Heat message, and 1 Exhaustion level is added when the turn ends.</li>
<li><strong>Checks:</strong> open the Starship Maneuvers item and roll a few checks.</li>
</ol>
<p>Run the tool again to reset the scene and the ships.</p>`;

async function neonStarshipTestScene() {
  const ok = await foundry.applications.api.DialogV2.confirm({ window: { title: "Starship Test Scene" },
    content: "<p>Create (or reset) the <strong>Neon Starship Test</strong> scene with 2 player ships, 2 enemy ships and a test checklist?</p>", rejectClose: false });
  if ( !ok ) return;
  const pack = game.packs.get(`${NEON_SHIP}.bestiary`);
  const index = await pack.getIndex();
  const folder = game.folders.find(f => (f.type === "Actor") && (f.name === "Neon Starship Test"))
    ?? await Folder.implementation.create({ name: "Neon Starship Test", type: "Actor" });
  await Actor.implementation.deleteDocuments(game.actors.filter(a => a.folder?.id === folder.id).map(a => a.id));
  await Scene.implementation.deleteDocuments(game.scenes.filter(s => s.name === "Neon Starship Test").map(s => s.id));
  const scene = await Scene.implementation.create({ name: "Neon Starship Test", width: 1800, height: 1000, padding: 0.1,
    backgroundColor: "#0b0b1a", grid: { type: CONST.GRID_TYPES.HEXODDR, size: 100, distance: 500, units: "ft" },
    tokenVision: false, fog: { exploration: false } });
  const d = scene.dimensions, grid = scene.grid;
  const o = grid.getOffset({ x: d.sceneX + grid.sizeX, y: d.sceneY + grid.sizeY });
  const tokens = [];
  for ( const [name, i, j, rotation] of NEON_TEST_SHIPS ) {
    const entry = index.find(e => e.name === name);
    if ( !entry ) continue;
    const actor = await game.actors.importFromCompendium(pack, entry._id, { folder: folder.id });
    const { x, y } = grid.getTopLeftPoint({ i: o.i + i, j: o.j + j });
    tokens.push((await actor.getTokenDocument({ x, y, rotation, width: 1, height: 1, ...neonTokenLevel(scene) })).toObject());
  }
  await scene.createEmbeddedDocuments("Token", tokens);
  await scene.activate();
  let journal = game.journal.getName("Neon Starship Test Checklist");
  if ( journal ) await journal.pages.contents[0]?.update({ "text.content": NEON_TEST_CHECKLIST });
  else journal = await JournalEntry.implementation.create({ name: "Neon Starship Test Checklist",
    pages: [{ name: "Checklist", type: "text", text: { content: NEON_TEST_CHECKLIST } }] });
  journal.sheet.render(true);
}

Hooks.on("getSceneControlButtons", controls => {
  const tools = game.user.isGM && controls.tokens?.tools;
  if ( !tools ) return;
  tools.neonShipTest = { name: "neonShipTest", title: "Neon Starship Test Scene", icon: "fa-solid fa-rocket", order: 103,
    button: true, visible: true, onChange: () => neonStarshipTestScene() };
});

Hooks.once("init", () => {
  const mod = game.modules.get(NEON_SHIP);
  mod.api = { ...(mod.api ?? {}), starshipTestScene: neonStarshipTestScene };
});
