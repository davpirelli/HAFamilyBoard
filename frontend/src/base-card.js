import styles from "./cards.scss?inline";
import { translator } from "./i18n.js";

/** Rende sicuro un testo da inserire nell'HTML. */
export const esc = (value) =>
  String(value ?? "").replace(
    /[&<>"']/g,
    (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c],
  );

/** Sensori FamilyBoard di un certo tipo ("today" o "stars"). */
export const findEntities = (hass, type) =>
  Object.keys(hass.states).filter(
    (id) => id.startsWith("sensor.") && hass.states[id].attributes.familyboard_type === type,
  );

/** Base comune: ridisegna solo quando cambiano gli stati usati dalla card. */
export class BaseCard extends HTMLElement {
  setConfig(config) {
    this.config = config;
    this._key = null;
    if (this._hass) this.hass = this._hass;
  }

  set hass(hass) {
    this._hass = hass;
    this.t = translator(hass.language);
    if (!this.shadowRoot) {
      this.attachShadow({ mode: "open" }).innerHTML =
        `<style>${styles}</style><ha-card><div class="content"></div></ha-card>`;
      this._content = this.shadowRoot.querySelector(".content");
      this._content.addEventListener("click", (ev) => this._onClick(ev));
    }
    // Solo i dati mostrati: la posizione delle persone cambia di continuo
    const persons = this.allPersons().map((id) => {
      const { friendly_name, entity_picture, user_id } = hass.states[id].attributes;
      return [id, friendly_name, entity_picture, user_id];
    });
    const key = JSON.stringify([hass.language, persons, this.stateKey()]);
    if (key === this._key) return;
    this._key = key;
    this.refresh();
  }

  /** Dati che, cambiando, richiedono di ridisegnare la card. */
  stateKey() {
    return this.entityIds().map((id) => this._hass.states[id]);
  }

  refresh() {
    if (this._content) this._content.innerHTML = this.render();
  }

  allPersons() {
    return Object.keys(this._hass.states).filter((id) => id.startsWith("person."));
  }

  /** Foto della persona, oppure la sua iniziale. */
  avatar(personId) {
    const attributes = this._hass.states[personId]?.attributes || {};
    const name = this.personName(personId);
    const picture = attributes.entity_picture;
    return picture
      ? `<img class="avatar" src="${esc(picture)}" alt="" title="${esc(name)}">`
      : `<span class="avatar" title="${esc(name)}" aria-hidden="true">${esc(name[0]?.toUpperCase())}</span>`;
  }

  personName(personId) {
    return this._hass.states[personId]?.attributes?.friendly_name || personId.split(".")[1] || "";
  }

  async _onClick(ev) {
    const button = ev.target.closest("button[data-action]");
    if (!button || button.disabled) return;
    // Evita doppi invii: al cambio di stato la card viene ridisegnata
    button.disabled = true;
    try {
      await this.onAction(button.dataset.action, button.dataset, button);
    } catch (err) {
      // Home Assistant mostra già l'errore all'utente
      console.warn("FamilyBoard:", err);
    } finally {
      button.disabled = false;
    }
  }

  call(service, data) {
    return this._hass.callService("familyboard", service, data);
  }

  getCardSize() {
    return 4;
  }
}

/** Registra la card e la rende disponibile nel selettore di Home Assistant. */
export function registerCard(type, element, name, descriptionKey) {
  if (customElements.get(type)) return;
  customElements.define(type, element);
  window.customCards = window.customCards || [];
  window.customCards.push({
    type,
    name,
    description: translator()(descriptionKey),
    preview: true,
  });
}
