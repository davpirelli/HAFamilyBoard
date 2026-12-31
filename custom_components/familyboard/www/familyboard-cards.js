const $ = ".content{padding:16px;color:var(--primary-text-color)}header{display:flex;align-items:baseline;justify-content:space-between;gap:8px;margin-bottom:8px}h2,h3{margin:0;font-weight:500}h2{font-size:1.25rem}h3{font-size:.9rem;margin-bottom:4px}ul{list-style:none;margin:0;padding:0}.muted{font-size:.85rem;color:var(--secondary-text-color)}.empty{margin:8px 0;color:var(--secondary-text-color)}.all-done{display:flex;align-items:center;gap:8px;margin:4px 0 8px;color:var(--success-color, #43a047)}.row{display:flex;align-items:center;gap:8px;min-height:48px;padding:4px 0}.row .main{flex:1;min-width:0}.row .name{overflow-wrap:anywhere}.row.done .name{text-decoration:line-through;color:var(--secondary-text-color)}.row.done .avatars,.row.done .chore-icon{opacity:.5}.row.done .check{color:var(--success-color, #43a047)}.chore-icon{flex:none;margin-right:4px;color:var(--primary-color)}.avatar{display:inline-flex;flex:none;align-items:center;justify-content:center;box-sizing:border-box;width:36px;height:36px;border:2px solid var(--ha-card-background, var(--card-background-color, #fff));border-radius:50%;object-fit:cover;background:var(--primary-color);color:var(--text-primary-color, #fff);font-weight:500}.avatars{display:flex;flex:none}.avatars .avatar+.avatar{margin-left:-10px}button{border:0;background:none;color:inherit;font:inherit;cursor:pointer}button:focus-visible{outline:2px solid var(--primary-color)}button:disabled{opacity:.35;cursor:default}button.icon{display:inline-flex;flex:none;align-items:center;justify-content:center;width:44px;height:44px;padding:0;border-radius:50%}button.icon:not(:disabled):hover{background:var(--secondary-background-color)}button.text{min-height:44px;padding:0 16px;border-radius:22px;background:var(--primary-color);color:var(--text-primary-color, #fff)}.tomorrow{margin-top:8px;padding-top:12px;border-top:1px solid var(--divider-color)}.tomorrow li{display:flex;justify-content:space-between;gap:12px;padding:3px 0;font-size:.9rem}.child+.child{margin-top:12px;padding-top:12px;border-top:1px solid var(--divider-color)}.stars{display:flex;flex-wrap:wrap;gap:4px;color:var(--disabled-text-color)}.stars .full{color:var(--familyboard-star-color, #f5a623)}.reward{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:8px;margin-top:8px}@media (prefers-reduced-motion: no-preference){.reached .full{animation:pop .5s ease-out 2}}@keyframes pop{50%{transform:scale(1.35) rotate(18deg)}}.panel{display:grid;gap:8px;margin:4px 0 12px;padding:12px;border-radius:12px;background:var(--secondary-background-color)}.panel input{box-sizing:border-box;width:100%;min-height:44px;padding:0 12px;border:1px solid var(--divider-color);border-radius:8px;background:var(--card-background-color);color:inherit;font:inherit}.actions,.chips{display:flex;flex-wrap:wrap;gap:8px}.actions{justify-content:flex-end}.error{margin:0;color:var(--error-color)}button.text.plain{background:none;color:var(--primary-color)}button[aria-disabled]{opacity:.35}.chip{display:inline-flex;align-items:center;gap:8px;min-height:44px;padding:2px 14px 2px 4px;border:2px solid var(--divider-color);border-radius:24px}.chip[aria-pressed=true]{border-color:var(--primary-color);background:var(--card-background-color)}.chip[aria-pressed=false] .avatar{opacity:.4}.week-header{flex-wrap:wrap;align-items:center}.nav{display:flex;align-items:center}.content{container-type:inline-size}.week{display:grid;grid-auto-flow:column;grid-auto-columns:min(78%,240px);gap:8px;overflow-x:auto;overscroll-behavior-x:contain;scroll-snap-type:x mandatory;scrollbar-width:none}.week::-webkit-scrollbar{display:none}.day{scroll-snap-align:center;min-width:0;padding:8px;border:1px solid var(--divider-color);border-radius:12px}.day h3:first-letter{text-transform:uppercase}.day p{margin:4px 0}.day.today{border:2px solid var(--primary-color);padding:7px}.day.past{opacity:.6}.week-chore{display:flex;align-items:flex-start;gap:8px;width:100%;min-height:44px;padding:6px 4px;border-radius:8px;text-align:start}.week-chore:hover,.week-chore[aria-expanded=true]{background:var(--secondary-background-color)}.week-chore ha-icon{--mdc-icon-size: 20px;flex:none;color:var(--primary-color)}.week-chore .main{min-width:0;overflow-wrap:anywhere}.week-chore .name,.week-chore .muted{display:block}.week-chore.done .name{text-decoration:line-through;color:var(--secondary-text-color)}.week-chore.done ha-icon{color:var(--success-color, #43a047)}@container (min-width: 760px){.week{grid-auto-columns:minmax(0,1fr);overflow:visible}.day{padding:8px 4px}.day.today{padding:7px 3px}.week-chore{flex-direction:column;gap:2px}}", b = {
  it: {
    edit: "Cambia chi fa: {name}",
    onlyOn: "Solo per {day}",
    save: "Salva",
    cancel: "Annulla",
    restore: "Torna al turno normale",
    done: "Fatto",
    undo: "Da rifare",
    week: "Settimana",
    previous: "Settimana precedente",
    next: "Settimana successiva",
    free: "Libero",
    pinTitle: "PIN dei genitori",
    confirm: "Conferma",
    pin_invalid: "PIN sbagliato.",
    pin_locked: "Troppi tentativi. Riprova tra 5 minuti.",
    genericError: "Operazione non riuscita.",
    weekDescription: "I turni della settimana.",
    today: "Compiti di oggi",
    tomorrow: "Domani",
    noChores: "Nessun compito per oggi",
    allDone: "Tutto fatto per oggi",
    progress: "{done} di {total}",
    markDone: "Segna come fatto: {name}",
    reopen: "Riapri: {name}",
    swapped: "turno scambiato",
    doneBy: "fatto da {name}",
    stars: "Stelline",
    noChildren: "Aggiungi un bambino dalla pagina dell'integrazione FamilyBoard",
    add: "Dai una stellina a {name}",
    remove: "Togli una stellina a {name}",
    count: "{count} stelline su {max}",
    reward: "Premio: {reward}",
    reached: "Premio raggiunto!",
    redeem: "Premio consegnato",
    missing: "Entità FamilyBoard non trovata",
    title: "Titolo",
    entity: "Entità",
    entities: "Bambini (vuoto = tutti)",
    showTomorrow: "Mostra i compiti di domani",
    todayDescription: "Chi deve fare cosa oggi.",
    starsDescription: "Le stelline dei bambini."
  },
  en: {
    edit: "Change who does: {name}",
    onlyOn: "Only for {day}",
    save: "Save",
    cancel: "Cancel",
    restore: "Back to the normal turn",
    done: "Done",
    undo: "Not done",
    week: "Week",
    previous: "Previous week",
    next: "Next week",
    free: "Free",
    pinTitle: "Parents' PIN",
    confirm: "Confirm",
    pin_invalid: "Wrong PIN.",
    pin_locked: "Too many attempts. Try again in 5 minutes.",
    genericError: "Something went wrong.",
    weekDescription: "This week's turns.",
    today: "Today's chores",
    tomorrow: "Tomorrow",
    noChores: "No chores for today",
    allDone: "All done for today",
    progress: "{done} of {total}",
    markDone: "Mark as done: {name}",
    reopen: "Reopen: {name}",
    swapped: "turn swapped",
    doneBy: "done by {name}",
    stars: "Stars",
    noChildren: "Add a child from the FamilyBoard integration page",
    add: "Give a star to {name}",
    remove: "Take a star from {name}",
    count: "{count} stars out of {max}",
    reward: "Reward: {reward}",
    reached: "Reward reached!",
    redeem: "Reward delivered",
    missing: "FamilyBoard entity not found",
    title: "Title",
    entity: "Entity",
    entities: "Children (empty = all)",
    showTomorrow: "Show tomorrow's chores",
    todayDescription: "Who does what today.",
    starsDescription: "The children's stars."
  }
};
function l(o) {
  const t = b[(o || navigator.language || "en").split("-")[0]] || b.en;
  return (e, i = {}) => t[e].replace(/\{(\w+)\}/g, (a, n) => i[n] ?? "");
}
const s = (o) => String(o ?? "").replace(
  /[&<>"']/g,
  (t) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[t]
), _ = (o, t) => Object.keys(o.states).filter(
  (e) => e.startsWith("sensor.") && o.states[e].attributes.familyboard_type === t
);
class w extends HTMLElement {
  setConfig(t) {
    this.config = t, this._key = null, this._hass && (this.hass = this._hass);
  }
  set hass(t) {
    this._hass = t, this.t = l(t.language), this.shadowRoot || (this.attachShadow({ mode: "open" }).innerHTML = `<style>${$}</style><ha-card><div class="content"></div></ha-card>`, this._content = this.shadowRoot.querySelector(".content"), this._content.addEventListener("click", (a) => this._onClick(a)));
    const e = this.allPersons().map((a) => {
      const { friendly_name: n, entity_picture: r, user_id: d } = t.states[a].attributes;
      return [a, n, r, d];
    }), i = JSON.stringify([t.language, e, this.stateKey()]);
    i !== this._key && (this._key = i, this.refresh());
  }
  /** Dati che, cambiando, richiedono di ridisegnare la card. */
  stateKey() {
    return this.entityIds().map((t) => this._hass.states[t]);
  }
  refresh() {
    this._content && (this._content.innerHTML = this.render());
  }
  allPersons() {
    return Object.keys(this._hass.states).filter((t) => t.startsWith("person."));
  }
  /** Foto della persona, oppure la sua iniziale. */
  avatar(t) {
    const e = this._hass.states[t]?.attributes || {}, i = this.personName(t), a = e.entity_picture;
    return a ? `<img class="avatar" src="${s(a)}" alt="" title="${s(i)}">` : `<span class="avatar" title="${s(i)}" aria-hidden="true">${s(i[0]?.toUpperCase())}</span>`;
  }
  personName(t) {
    return this._hass.states[t]?.attributes?.friendly_name || t.split(".")[1] || "";
  }
  async _onClick(t) {
    const e = t.target.closest("button[data-action]");
    if (!(!e || e.disabled)) {
      e.disabled = !0;
      try {
        await this.onAction(e.dataset.action, e.dataset, e);
      } catch (i) {
        console.warn("FamilyBoard:", i);
      } finally {
        e.disabled = !1;
      }
    }
  }
  call(t, e) {
    return this._hass.callService("familyboard", t, e);
  }
  getCardSize() {
    return 4;
  }
}
function m(o, t, e, i) {
  customElements.get(o) || (customElements.define(o, t), window.customCards = window.customCards || [], window.customCards.push({
    type: o,
    name: e,
    description: l()(i),
    preview: !0
  }));
}
const k = 6e4;
class C extends w {
  entityIds() {
    return this.config.entities?.length ? this.config.entities : _(this._hass, "stars");
  }
  render() {
    const t = this.entityIds().map((e) => this._hass.states[e]).filter((e) => e?.attributes.child_id);
    return `
      <header><h2>${s(this.config.title || this.t("stars"))}</h2></header>
      ${t.length ? `<ul>${t.map((e) => this._child(e)).join("")}</ul>` : `<p class="empty">${this.t("noChildren")}</p>`}`;
  }
  /** Solo estetica: il controllo vero dei permessi è nell'integrazione. */
  _isParent(t) {
    return (t || []).some(
      (e) => this._hass.states[e]?.attributes.user_id === this._hass.user?.id
    );
  }
  _child(t) {
    const { child_id: e, person: i, max_stars: a, reward: n, reward_reached: r, parents: d } = t.attributes, c = t.attributes.pin_required, h = Number(t.state) || 0, f = s(this.personName(i)), g = c || this._isParent(d), y = (u, p, v) => `
      <button class="icon" data-action="${u}" data-child="${s(e)}" data-pin="${!!c}" ${v ? "disabled" : ""}
        aria-label="${this.t(u, { name: f })}"><ha-icon icon="${p}"></ha-icon></button>`;
    return `
      <li class="child ${r ? "reached" : ""}">
        <div class="row">
          ${this.avatar(i)}
          <div class="main">
            <div class="name">${f}</div>
            ${n ? `<div class="muted">${this.t("reward", { reward: s(n) })}</div>` : ""}
          </div>
          ${g ? y("remove", "mdi:minus", h <= 0) + y("add", "mdi:plus", r) : ""}
        </div>
        <div class="stars" role="img" aria-label="${this.t("count", { count: h, max: Number(a) })}">
          ${Array.from(
      { length: Number(a) || 0 },
      (u, p) => `<ha-icon class="${p < h ? "full" : ""}" icon="${p < h ? "mdi:star" : "mdi:star-outline"}"></ha-icon>`
    ).join("")}
        </div>
        ${r ? `<div class="reward"><strong>${this.t("reached")}</strong>
                ${g ? `<button class="text" data-action="redeem" data-child="${s(e)}" data-pin="${!!c}">${this.t("redeem")}</button>` : ""}
              </div>` : ""}
        ${this._pending?.child === e ? this._pinForm() : ""}
      </li>`;
  }
  _pinForm() {
    return `
      <form class="panel">
        <label for="pin">${this.t("pinTitle")}</label>
        <input id="pin" type="password" inputmode="numeric" autocomplete="off" maxlength="8" required>
        ${this._error ? `<p class="error" role="alert">${this.t(this._error)}</p>` : ""}
        <div class="actions">
          <button type="button" class="text plain" data-action="cancel">${this.t("cancel")}</button>
          <button type="submit" class="text">${this.t("confirm")}</button>
        </div>
      </form>`;
  }
  refresh() {
    const t = this._content?.querySelector("#pin")?.value;
    super.refresh();
    const e = this._content?.querySelector("form");
    e && (t && !this._error && (e.querySelector("input").value = t), e.querySelector("input").focus(), e.addEventListener("submit", (i) => {
      i.preventDefault(), this._send(this._pending, e.querySelector("input").value);
    }));
  }
  disconnectedCallback() {
    this._forgetPin();
  }
  _forgetPin() {
    clearTimeout(this._pinTimer), this._pin = null;
  }
  async onAction(t, { child: e, pin: i }) {
    t === "cancel" ? (this._pending = this._error = null, this.refresh()) : i === "true" && !this._pin ? (this._pending = { action: t, child: e }, this._error = null, this.refresh()) : await this._send({ action: t, child: e }, this._pin);
  }
  /** Invia la modifica; il PIN non passa dalle azioni, che HA salva nel database. */
  async _send(t, e) {
    try {
      await this._hass.callWS({ type: "familyboard/stars", ...t, ...e ? { pin: e } : {} }), this._pending = this._error = null, e && (this._forgetPin(), this._pin = e, this._pinTimer = setTimeout(() => this._forgetPin(), k));
    } catch (i) {
      console.warn("FamilyBoard:", i), this._forgetPin(), this._pending = t, this._error = ["pin_invalid", "pin_locked"].includes(i.translation_key) ? i.translation_key : "genericError";
    }
    this.refresh();
  }
  static getStubConfig() {
    return {};
  }
  static getConfigForm() {
    const t = l(document.documentElement.lang);
    return {
      schema: [
        { name: "title", selector: { text: {} } },
        {
          name: "entities",
          selector: { entity: { integration: "familyboard", domain: "sensor", multiple: !0 } }
        }
      ],
      computeLabel: (e) => t(e.name)
    };
  }
}
class x extends w {
  isEditing(t, e) {
    return this._edit?.chore === t.chore_id && this._edit?.date === e;
  }
  formatDate(t, e) {
    return new Intl.DateTimeFormat(this._hass.language, e).format(/* @__PURE__ */ new Date(`${t}T12:00`));
  }
  /** Giorno leggibile, ad esempio "giovedì 7". Composto a mano: in inglese Intl darebbe "7 Thursday". */
  dayName(t, e = "long") {
    return `${this.formatDate(t, { weekday: e })} ${this.formatDate(t, { day: "numeric" })}`;
  }
  /** Pannello per cambiare chi fa il compito; nei giorni passati resta solo "fatto". */
  editor(t, e, { showDone: i = !1 } = {}) {
    const a = `data-chore="${s(t.chore_id)}" data-date="${e}"`, n = e < this._today, r = this.allPersons().map(
      (d) => `
        <button class="chip" data-action="toggle" data-person="${s(d)}"
          aria-pressed="${this._edit.persons.includes(d)}">${this.avatar(d)}${s(this.personName(d))}</button>`
    );
    return `
      <div class="panel">
        <strong>${s(t.name)}</strong>
        <span class="muted">${this.t("onlyOn", { day: this.dayName(e) })}</span>
        ${n ? "" : `<div class="chips">${r.join("")}</div>`}
        <div class="actions">
          ${!n && t.swapped ? `<button class="text plain" data-action="restore" ${a}>${this.t("restore")}</button>` : ""}
          <button class="text plain" data-action="cancel">${this.t("cancel")}</button>
          ${i && e <= this._today ? `<button class="text plain" data-action="${t.done ? "reopen" : "done"}" ${a}>${this.t(t.done ? "undo" : "done")}</button>` : ""}
          ${n ? "" : `<button class="text" data-action="save" ${a}>${this.t("save")}</button>`}
        </div>
      </div>`;
  }
  /** Compito mostrato dalla card, cercato per id e giorno. */
  findChore(t, e) {
    const i = this._hass.states[this.entityIds()[0]]?.attributes;
    return e === i?.date && i.chores.find((a) => a.chore_id === t);
  }
  async onAction(t, { chore: e, date: i, person: a }, n) {
    switch (t) {
      case "edit":
        this._edit = this.isEditing({ chore_id: e }, i) ? null : { chore: e, date: i, persons: [...this.findChore(e, i).persons] }, this.refresh();
        return;
      case "toggle": {
        const { persons: r } = this._edit;
        this._edit.persons = r.includes(a) ? r.filter((d) => d !== a) : [...r, a], n.setAttribute("aria-pressed", String(this._edit.persons.includes(a))), this._content.querySelector("[data-action=save]").toggleAttribute(
          "aria-disabled",
          !this._edit.persons.length
        );
        return;
      }
      case "save":
        if (!this._edit.persons.length) return;
        await this.call("swap_turn", { chore: e, date: i, persons: this._edit.persons });
        break;
      case "restore":
        await this.call("swap_turn", { chore: e, date: i, restore: !0 });
        break;
      case "done":
      case "reopen":
        await this.call("set_chore_done", { chore: e, date: i, done: t === "done" });
        break;
    }
    this._edit = null, this.refresh();
  }
}
class S extends x {
  entityIds() {
    const t = this.config.entity || _(this._hass, "today")[0];
    return t ? [t] : [];
  }
  render() {
    const t = this._hass.states[this.entityIds()[0]]?.attributes;
    if (!t?.chores) return `<p class="empty">${this.t("missing")}</p>`;
    const { chores: e, tomorrow: i, date: a } = t;
    this._today = a;
    const n = e.filter((d) => d.done).length;
    let r = "";
    return e.length ? n === e.length && (r = `<p class="all-done"><ha-icon icon="mdi:check-all"></ha-icon>${this.t("allDone")}</p>`) : r = `<p class="empty">${this.t("noChores")}</p>`, `
      <header>
        <h2>${s(this.config.title || this.t("today"))}</h2>
        ${e.length ? `<span class="muted">${this.t("progress", { done: n, total: e.length })}</span>` : ""}
      </header>
      ${r}
      <ul>${e.map((d) => this._chore(d, a)).join("")}</ul>
      ${this.config.show_tomorrow !== !1 && i?.length ? this._tomorrow(i) : ""}`;
  }
  _chore(t, e) {
    const i = s(t.name), a = [s(t.persons.map((n) => this.personName(n)).join(" + "))];
    return t.done && t.done_by ? a.push(this.t("doneBy", { name: s(this.personName(t.done_by)) })) : !t.done && t.reminder && a.push(s(t.reminder.slice(0, 5))), t.swapped && a.push(this.t("swapped")), `
      <li class="row ${t.done ? "done" : ""}">
        <ha-icon class="chore-icon" icon="${s(t.icon)}"></ha-icon>
        <div class="main">
          <div class="name">${i}</div>
          <div class="muted">${a.join(" · ")}</div>
        </div>
        <div class="avatars">${t.persons.map((n) => this.avatar(n)).join("")}</div>
        ${t.done ? "" : `<button class="icon" data-action="edit" data-chore="${s(t.chore_id)}" data-date="${e}"
                aria-label="${this.t("edit", { name: i })}" title="${this.t("edit", { name: i })}">
                <ha-icon icon="mdi:swap-horizontal"></ha-icon></button>`}
        <button class="icon check" data-action="${t.done ? "reopen" : "done"}"
          data-chore="${s(t.chore_id)}" data-date="${e}" aria-pressed="${t.done}"
          aria-label="${this.t(t.done ? "reopen" : "markDone", { name: i })}">
          <ha-icon icon="${t.done ? "mdi:check-circle" : "mdi:circle-outline"}"></ha-icon>
        </button>
      </li>
      ${this.isEditing(t, e) ? `<li>${this.editor(t, e)}</li>` : ""}`;
  }
  _tomorrow(t) {
    const e = t.map(
      (i) => `
        <li><span>${s(i.name)}</span>
        <span class="muted">${s(i.persons.map((a) => this.personName(a)).join(" + "))}</span></li>`
    );
    return `<section class="tomorrow"><h3>${this.t("tomorrow")}</h3><ul>${e.join("")}</ul></section>`;
  }
  static getStubConfig() {
    return {};
  }
  static getConfigForm() {
    const t = l(document.documentElement.lang), e = { title: "title", entity: "entity", show_tomorrow: "showTomorrow" };
    return {
      schema: [
        { name: "title", selector: { text: {} } },
        { name: "entity", selector: { entity: { integration: "familyboard", domain: "sensor" } } },
        { name: "show_tomorrow", default: !0, selector: { boolean: {} } }
      ],
      computeLabel: (i) => t(e[i.name])
    };
  }
}
const T = -8, E = 52;
class D extends x {
  _offset = 0;
  set hass(t) {
    super.hass = t, this._subscribe(), this._watchWidth();
  }
  connectedCallback() {
    this._hass && (this._subscribe(), this._watchWidth());
  }
  /** Ruotando il telefono cambia la disposizione e lo scorrimento si perde: si torna a oggi. */
  _watchWidth() {
    if (this._resize || !this.isConnected) return;
    let t;
    this._resize = new ResizeObserver(([e]) => {
      const i = t;
      t = Math.round(e.contentRect.width), i !== void 0 && i !== t && this._centerToday();
    }), this._resize.observe(this._content);
  }
  disconnectedCallback() {
    this._resize?.disconnect(), this._resize = null, this._unsubscribe();
  }
  /** Riceve la settimana scelta e i suoi aggiornamenti. */
  async _subscribe() {
    if (this._subscription || !this.isConnected) return;
    const t = this._hass.connection.subscribeMessage(
      (e) => {
        this._subscription === t && (this._week = e, this._today = e.today, this._failed = !1, this.refresh());
      },
      { type: "familyboard/subscribe_week", offset: this._offset }
    );
    this._subscription = t;
    try {
      await t;
    } catch (e) {
      console.warn("FamilyBoard:", e), this._failed = !0, this.refresh();
    }
  }
  _unsubscribe() {
    this._subscription?.then((t) => t()).catch(() => {
    }), this._subscription = null;
  }
  // I dati arrivano dalla sottoscrizione, non dalle entità
  stateKey() {
    return null;
  }
  findChore(t, e) {
    return this._week?.days.find((i) => i.date === e)?.chores.find((i) => i.chore_id === t);
  }
  render() {
    if (this._failed) return `<p class="empty">${this.t("missing")}</p>`;
    if (!this._week) return "";
    const { days: t, today: e } = this._week, i = [t[0].date, t[6].date].map((r) => this.formatDate(r, { day: "numeric", month: "short" })).join(" – "), a = this._edit && this.findChore(this._edit.chore, this._edit.date), n = (r, d, c) => `
      <button class="icon" data-action="${r}" aria-label="${this.t(r)}" ${c ? "disabled" : ""}>
        <ha-icon icon="${d}"></ha-icon></button>`;
    return `
      <header class="week-header">
        <h2>${s(this.config.title || this.t("week"))}</h2>
        <div class="nav">
          ${n("previous", "mdi:chevron-left", this._offset <= T)}
          <span class="muted">${i}</span>
          ${n("next", "mdi:chevron-right", this._offset >= E)}
        </div>
      </header>
      ${a ? this.editor(a, this._edit.date, { showDone: !0 }) : ""}
      <div class="week">${t.map((r) => this._day(r, e)).join("")}</div>`;
  }
  /** Ridisegna mantenendo il giorno in vista; una settimana appena aperta parte da oggi. */
  refresh() {
    const t = this._content?.querySelector(".week")?.scrollLeft;
    super.refresh();
    const e = this._content?.querySelector(".week");
    if (!e?.clientWidth) return;
    const i = this._week.days[0].date;
    if (this._shownWeek === i) {
      e.scrollLeft = t;
      return;
    }
    this._shownWeek = i, this._centerToday();
  }
  /** Porta oggi al centro, se la settimana mostrata lo contiene. */
  _centerToday() {
    const t = this._content?.querySelector(".week"), e = t?.querySelector(".today");
    if (!e) return;
    const [i, a] = [t, e].map((n) => n.getBoundingClientRect());
    t.scrollLeft += a.left - i.left - (i.width - a.width) / 2;
  }
  _day({ date: t, chores: e }, i) {
    return `
      <section class="day ${t === i ? "today" : ""} ${t < i ? "past" : ""}">
        <h3>${s(this.dayName(t, "short"))}</h3>
        ${e.map((a) => this._chore(a, t)).join("") || `<p class="muted">${this.t("free")}</p>`}
      </section>`;
  }
  _chore(t, e) {
    const i = t.persons.map((a) => this.personName(a)).join(" + ");
    return `
      <button class="week-chore ${t.done ? "done" : ""}" data-action="edit"
        data-chore="${s(t.chore_id)}" data-date="${e}" aria-expanded="${this.isEditing(t, e)}">
        <ha-icon icon="${t.done ? "mdi:check-circle" : s(t.icon)}"></ha-icon>
        <span class="main">
          <span class="name">${s(t.name)}</span>
          <span class="muted">${s(i)}${t.swapped ? ` · ${this.t("swapped")}` : ""}</span>
        </span>
      </button>`;
  }
  async onAction(t, e, i) {
    if (t === "previous" || t === "next") {
      this._offset += t === "next" ? 1 : -1, this._edit = null, this._unsubscribe(), this._subscribe();
      return;
    }
    await super.onAction(t, e, i), t === "edit" && this._edit && this._content.querySelector(".panel").scrollIntoView({ block: "nearest" });
  }
  getCardSize() {
    return 8;
  }
  /** Nelle dashboard a sezioni occupa tutta la larghezza. */
  getGridOptions() {
    return { columns: "full", rows: "auto" };
  }
  static getStubConfig() {
    return {};
  }
  static getConfigForm() {
    const t = l(document.documentElement.lang);
    return {
      schema: [{ name: "title", selector: { text: {} } }],
      computeLabel: () => t("title")
    };
  }
}
async function N() {
  for (let o = 0; o < 100 && !window.customElements.get("home-assistant"); o++)
    await new Promise((t) => setTimeout(t, 100));
}
await N();
m("familyboard-today-card", S, "FamilyBoard Today", "todayDescription");
m("familyboard-week-card", D, "FamilyBoard Week", "weekDescription");
m("familyboard-stars-card", C, "FamilyBoard Stars", "starsDescription");
window.dispatchEvent(new Event("ll-rebuild"));
