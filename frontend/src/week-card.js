import { esc } from "./base-card.js";
import { ChoreCard } from "./chore-card.js";
import { translator } from "./i18n.js";

const FIRST_WEEK = -8;
const LAST_WEEK = 52;

/** Turni da lunedì a domenica, aggiornati in tempo reale. */
export class WeekCard extends ChoreCard {
  _offset = 0;

  set hass(hass) {
    super.hass = hass;
    this._subscribe();
    this._watchWidth();
  }

  connectedCallback() {
    if (!this._hass) return;
    this._subscribe();
    this._watchWidth();
  }

  /** Ruotando il telefono cambia la disposizione e lo scorrimento si perde: si torna a oggi. */
  _watchWidth() {
    if (this._resize || !this.isConnected) return;
    let width;
    this._resize = new ResizeObserver(([entry]) => {
      const previous = width;
      width = Math.round(entry.contentRect.width);
      if (previous !== undefined && previous !== width) this._centerToday();
    });
    this._resize.observe(this._content);
  }

  disconnectedCallback() {
    this._resize?.disconnect();
    this._resize = null;
    this._unsubscribe();
  }

  /** Riceve la settimana scelta e i suoi aggiornamenti. */
  async _subscribe() {
    if (this._subscription || !this.isConnected) return;
    const subscription = this._hass.connection.subscribeMessage(
      (week) => {
        if (this._subscription !== subscription) return;
        this._week = week;
        this._today = week.today;
        this._failed = false;
        this.refresh();
      },
      { type: "familyboard/subscribe_week", offset: this._offset },
    );
    this._subscription = subscription;
    try {
      await subscription;
    } catch (err) {
      console.warn("FamilyBoard:", err);
      this._failed = true;
      this.refresh();
    }
  }

  _unsubscribe() {
    this._subscription?.then((stop) => stop()).catch(() => {});
    this._subscription = null;
  }

  // I dati arrivano dalla sottoscrizione, non dalle entità
  stateKey() {
    return null;
  }

  findChore(chore, date) {
    return this._week?.days
      .find((d) => d.date === date)
      ?.chores.find((c) => c.chore_id === chore);
  }

  render() {
    if (this._failed) return `<p class="empty">${this.t("missing")}</p>`;
    if (!this._week) return "";
    const { days, today } = this._week;
    const range = [days[0].date, days[6].date]
      .map((d) => this.formatDate(d, { day: "numeric", month: "short" }))
      .join(" – ");
    const editing = this._edit && this.findChore(this._edit.chore, this._edit.date);
    const nav = (action, icon, disabled) => `
      <button class="icon" data-action="${action}" aria-label="${this.t(action)}" ${disabled ? "disabled" : ""}>
        <ha-icon icon="${icon}"></ha-icon></button>`;

    return `
      <header class="week-header">
        <h2>${esc(this.config.title || this.t("week"))}</h2>
        <div class="nav">
          ${nav("previous", "mdi:chevron-left", this._offset <= FIRST_WEEK)}
          <span class="muted">${range}</span>
          ${nav("next", "mdi:chevron-right", this._offset >= LAST_WEEK)}
        </div>
      </header>
      ${editing ? this.editor(editing, this._edit.date, { showDone: true }) : ""}
      <div class="week">${days.map((d) => this._day(d, today)).join("")}</div>`;
  }

  /** Ridisegna mantenendo il giorno in vista; una settimana appena aperta parte da oggi. */
  refresh() {
    const scroll = this._content?.querySelector(".week")?.scrollLeft;
    super.refresh();
    const week = this._content?.querySelector(".week");
    if (!week?.clientWidth) return;
    const monday = this._week.days[0].date;
    if (this._shownWeek === monday) {
      week.scrollLeft = scroll;
      return;
    }
    this._shownWeek = monday;
    this._centerToday();
  }

  /** Porta oggi al centro, se la settimana mostrata lo contiene. */
  _centerToday() {
    const week = this._content?.querySelector(".week");
    const today = week?.querySelector(".today");
    if (!today) return;
    const [outer, inner] = [week, today].map((el) => el.getBoundingClientRect());
    week.scrollLeft += inner.left - outer.left - (outer.width - inner.width) / 2;
  }

  _day({ date, chores }, today) {
    return `
      <section class="day ${date === today ? "today" : ""} ${date < today ? "past" : ""}">
        <h3>${esc(this.dayName(date, "short"))}</h3>
        ${chores.map((c) => this._chore(c, date)).join("") || `<p class="muted">${this.t("free")}</p>`}
      </section>`;
  }

  _chore(chore, date) {
    const persons = chore.persons.map((p) => this.personName(p)).join(" + ");
    return `
      <button class="week-chore ${chore.done ? "done" : ""}" data-action="edit"
        data-chore="${esc(chore.chore_id)}" data-date="${date}" aria-expanded="${this.isEditing(chore, date)}">
        <ha-icon icon="${chore.done ? "mdi:check-circle" : esc(chore.icon)}"></ha-icon>
        <span class="main">
          <span class="name">${esc(chore.name)}</span>
          <span class="muted">${esc(persons)}${chore.swapped ? ` · ${this.t("swapped")}` : ""}</span>
        </span>
      </button>`;
  }

  async onAction(action, data, button) {
    if (action === "previous" || action === "next") {
      this._offset += action === "next" ? 1 : -1;
      this._edit = null;
      this._unsubscribe();
      this._subscribe();
      return;
    }
    await super.onAction(action, data, button);
    // Il pannello è in alto: su telefono potrebbe essere fuori dallo schermo
    if (action === "edit" && this._edit)
      this._content.querySelector(".panel").scrollIntoView({ block: "nearest" });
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
    const t = translator(document.documentElement.lang);
    return {
      schema: [{ name: "title", selector: { text: {} } }],
      computeLabel: () => t("title"),
    };
  }
}
