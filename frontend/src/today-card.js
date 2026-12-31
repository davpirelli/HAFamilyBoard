import { esc, findEntities } from "./base-card.js";
import { ChoreCard } from "./chore-card.js";
import { translator } from "./i18n.js";

/** Compiti di oggi con chi è di turno. */
export class TodayCard extends ChoreCard {
  entityIds() {
    const id = this.config.entity || findEntities(this._hass, "today")[0];
    return id ? [id] : [];
  }

  render() {
    const attributes = this._hass.states[this.entityIds()[0]]?.attributes;
    if (!attributes?.chores) return `<p class="empty">${this.t("missing")}</p>`;
    const { chores, tomorrow, date } = attributes;
    this._today = date;
    const done = chores.filter((c) => c.done).length;

    let summary = "";
    if (!chores.length) summary = `<p class="empty">${this.t("noChores")}</p>`;
    else if (done === chores.length)
      summary = `<p class="all-done"><ha-icon icon="mdi:check-all"></ha-icon>${this.t("allDone")}</p>`;

    return `
      <header>
        <h2>${esc(this.config.title || this.t("today"))}</h2>
        ${chores.length ? `<span class="muted">${this.t("progress", { done, total: chores.length })}</span>` : ""}
      </header>
      ${summary}
      <ul>${chores.map((c) => this._chore(c, date)).join("")}</ul>
      ${this.config.show_tomorrow !== false && tomorrow?.length ? this._tomorrow(tomorrow) : ""}`;
  }

  _chore(chore, date) {
    const name = esc(chore.name);
    const details = [esc(chore.persons.map((p) => this.personName(p)).join(" + "))];
    if (chore.done && chore.done_by)
      details.push(this.t("doneBy", { name: esc(this.personName(chore.done_by)) }));
    else if (!chore.done && chore.reminder) details.push(esc(chore.reminder.slice(0, 5)));
    if (chore.swapped) details.push(this.t("swapped"));

    return `
      <li class="row ${chore.done ? "done" : ""}">
        <ha-icon class="chore-icon" icon="${esc(chore.icon)}"></ha-icon>
        <div class="main">
          <div class="name">${name}</div>
          <div class="muted">${details.join(" · ")}</div>
        </div>
        <div class="avatars">${chore.persons.map((p) => this.avatar(p)).join("")}</div>
        ${
          chore.done
            ? ""
            : `<button class="icon" data-action="edit" data-chore="${esc(chore.chore_id)}" data-date="${date}"
                aria-label="${this.t("edit", { name })}" title="${this.t("edit", { name })}">
                <ha-icon icon="mdi:swap-horizontal"></ha-icon></button>`
        }
        <button class="icon check" data-action="${chore.done ? "reopen" : "done"}"
          data-chore="${esc(chore.chore_id)}" data-date="${date}" aria-pressed="${chore.done}"
          aria-label="${this.t(chore.done ? "reopen" : "markDone", { name })}">
          <ha-icon icon="${chore.done ? "mdi:check-circle" : "mdi:circle-outline"}"></ha-icon>
        </button>
      </li>
      ${this.isEditing(chore, date) ? `<li>${this.editor(chore, date)}</li>` : ""}`;
  }

  _tomorrow(chores) {
    const rows = chores.map(
      (c) => `
        <li><span>${esc(c.name)}</span>
        <span class="muted">${esc(c.persons.map((p) => this.personName(p)).join(" + "))}</span></li>`,
    );
    return `<section class="tomorrow"><h3>${this.t("tomorrow")}</h3><ul>${rows.join("")}</ul></section>`;
  }

  static getStubConfig() {
    return {};
  }

  static getConfigForm() {
    const t = translator(document.documentElement.lang);
    const labels = { title: "title", entity: "entity", show_tomorrow: "showTomorrow" };
    return {
      schema: [
        { name: "title", selector: { text: {} } },
        { name: "entity", selector: { entity: { integration: "familyboard", domain: "sensor" } } },
        { name: "show_tomorrow", default: true, selector: { boolean: {} } },
      ],
      computeLabel: (field) => t(labels[field.name]),
    };
  }
}
