import { BaseCard, esc, findEntities } from "./base-card.js";
import { translator } from "./i18n.js";

// Dopo un PIN corretto si possono dare più stelline senza ridigitarlo
const PIN_MEMORY_MS = 60_000;

/** Stelline dei bambini; i pulsanti compaiono ai genitori o, con il PIN attivo, a tutti. */
export class StarsCard extends BaseCard {
  entityIds() {
    return this.config.entities?.length
      ? this.config.entities
      : findEntities(this._hass, "stars");
  }

  render() {
    const children = this.entityIds()
      .map((id) => this._hass.states[id])
      .filter((state) => state?.attributes.child_id);
    return `
      <header><h2>${esc(this.config.title || this.t("stars"))}</h2></header>
      ${
        children.length
          ? `<ul>${children.map((c) => this._child(c)).join("")}</ul>`
          : `<p class="empty">${this.t("noChildren")}</p>`
      }`;
  }

  /** Solo estetica: il controllo vero dei permessi è nell'integrazione. */
  _isParent(parents) {
    return (parents || []).some(
      (id) => this._hass.states[id]?.attributes.user_id === this._hass.user?.id,
    );
  }

  _child(state) {
    const { child_id: id, person, max_stars: max, reward, reward_reached: reached, parents } =
      state.attributes;
    const pinRequired = state.attributes.pin_required;
    const count = Number(state.state) || 0;
    const name = esc(this.personName(person));
    const canEdit = pinRequired || this._isParent(parents);
    const button = (action, icon, disabled) => `
      <button class="icon" data-action="${action}" data-child="${esc(id)}" data-pin="${!!pinRequired}" ${disabled ? "disabled" : ""}
        aria-label="${this.t(action, { name })}"><ha-icon icon="${icon}"></ha-icon></button>`;

    return `
      <li class="child ${reached ? "reached" : ""}">
        <div class="row">
          ${this.avatar(person)}
          <div class="main">
            <div class="name">${name}</div>
            ${reward ? `<div class="muted">${this.t("reward", { reward: esc(reward) })}</div>` : ""}
          </div>
          ${canEdit ? button("remove", "mdi:minus", count <= 0) + button("add", "mdi:plus", reached) : ""}
        </div>
        <div class="stars" role="img" aria-label="${this.t("count", { count, max: Number(max) })}">
          ${Array.from(
            { length: Number(max) || 0 },
            (_, i) =>
              `<ha-icon class="${i < count ? "full" : ""}" icon="${i < count ? "mdi:star" : "mdi:star-outline"}"></ha-icon>`,
          ).join("")}
        </div>
        ${
          reached
            ? `<div class="reward"><strong>${this.t("reached")}</strong>
                ${canEdit ? `<button class="text" data-action="redeem" data-child="${esc(id)}" data-pin="${!!pinRequired}">${this.t("redeem")}</button>` : ""}
              </div>`
            : ""
        }
        ${this._pending?.child === id ? this._pinForm() : ""}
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
    // Un aggiornamento non deve cancellare il PIN che si sta scrivendo
    const typed = this._content?.querySelector("#pin")?.value;
    super.refresh();
    const form = this._content?.querySelector("form");
    if (!form) return;
    if (typed && !this._error) form.querySelector("input").value = typed;
    form.querySelector("input").focus();
    form.addEventListener("submit", (ev) => {
      ev.preventDefault();
      this._send(this._pending, form.querySelector("input").value);
    });
  }

  disconnectedCallback() {
    this._forgetPin();
  }

  _forgetPin() {
    clearTimeout(this._pinTimer);
    this._pin = null;
  }

  async onAction(action, { child, pin }) {
    if (action === "cancel") {
      this._pending = this._error = null;
      this.refresh();
    } else if (pin === "true" && !this._pin) {
      this._pending = { action, child };
      this._error = null;
      this.refresh();
    } else {
      await this._send({ action, child }, this._pin);
    }
  }

  /** Invia la modifica; il PIN non passa dalle azioni, che HA salva nel database. */
  async _send(request, pin) {
    try {
      await this._hass.callWS({ type: "familyboard/stars", ...request, ...(pin ? { pin } : {}) });
      this._pending = this._error = null;
      if (pin) {
        this._forgetPin();
        this._pin = pin;
        this._pinTimer = setTimeout(() => this._forgetPin(), PIN_MEMORY_MS);
      }
    } catch (err) {
      console.warn("FamilyBoard:", err);
      this._forgetPin();
      this._pending = request;
      this._error = ["pin_invalid", "pin_locked"].includes(err.translation_key)
        ? err.translation_key
        : "genericError";
    }
    this.refresh();
  }

  static getStubConfig() {
    return {};
  }

  static getConfigForm() {
    const t = translator(document.documentElement.lang);
    return {
      schema: [
        { name: "title", selector: { text: {} } },
        {
          name: "entities",
          selector: { entity: { integration: "familyboard", domain: "sensor", multiple: true } },
        },
      ],
      computeLabel: (field) => t(field.name),
    };
  }
}
