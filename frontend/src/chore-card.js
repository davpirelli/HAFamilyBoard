import { BaseCard, esc } from "./base-card.js";

/** Parte comune alle card dei compiti: "fatto" e cambio di persona per un solo giorno. */
export class ChoreCard extends BaseCard {
  isEditing(chore, date) {
    return this._edit?.chore === chore.chore_id && this._edit?.date === date;
  }

  formatDate(date, options) {
    // Mezzogiorno: evita che il fuso orario sposti il giorno
    return new Intl.DateTimeFormat(this._hass.language, options).format(new Date(`${date}T12:00`));
  }

  /** Giorno leggibile, ad esempio "giovedì 7". Composto a mano: in inglese Intl darebbe "7 Thursday". */
  dayName(date, weekday = "long") {
    return `${this.formatDate(date, { weekday })} ${this.formatDate(date, { day: "numeric" })}`;
  }

  /** Pannello per cambiare chi fa il compito; nei giorni passati resta solo "fatto". */
  editor(chore, date, { showDone = false } = {}) {
    const ids = `data-chore="${esc(chore.chore_id)}" data-date="${date}"`;
    const past = date < this._today;
    const chips = this.allPersons().map(
      (id) => `
        <button class="chip" data-action="toggle" data-person="${esc(id)}"
          aria-pressed="${this._edit.persons.includes(id)}">${this.avatar(id)}${esc(this.personName(id))}</button>`,
    );
    return `
      <div class="panel">
        <strong>${esc(chore.name)}</strong>
        <span class="muted">${this.t("onlyOn", { day: this.dayName(date) })}</span>
        ${past ? "" : `<div class="chips">${chips.join("")}</div>`}
        <div class="actions">
          ${!past && chore.swapped ? `<button class="text plain" data-action="restore" ${ids}>${this.t("restore")}</button>` : ""}
          <button class="text plain" data-action="cancel">${this.t("cancel")}</button>
          ${
            showDone && date <= this._today
              ? `<button class="text plain" data-action="${chore.done ? "reopen" : "done"}" ${ids}>${this.t(chore.done ? "undo" : "done")}</button>`
              : ""
          }
          ${past ? "" : `<button class="text" data-action="save" ${ids}>${this.t("save")}</button>`}
        </div>
      </div>`;
  }

  /** Compito mostrato dalla card, cercato per id e giorno. */
  findChore(chore, date) {
    const attributes = this._hass.states[this.entityIds()[0]]?.attributes;
    return date === attributes?.date && attributes.chores.find((c) => c.chore_id === chore);
  }

  async onAction(action, { chore, date, person }, button) {
    switch (action) {
      case "edit":
        this._edit = this.isEditing({ chore_id: chore }, date)
          ? null
          : { chore, date, persons: [...this.findChore(chore, date).persons] };
        this.refresh();
        return;
      case "toggle": {
        const { persons } = this._edit;
        this._edit.persons = persons.includes(person)
          ? persons.filter((id) => id !== person)
          : [...persons, person];
        // Senza ridisegnare, così resta il focus della tastiera
        button.setAttribute("aria-pressed", String(this._edit.persons.includes(person)));
        this._content.querySelector("[data-action=save]").toggleAttribute(
          "aria-disabled",
          !this._edit.persons.length,
        );
        return;
      }
      case "save":
        if (!this._edit.persons.length) return;
        await this.call("swap_turn", { chore, date, persons: this._edit.persons });
        break;
      case "restore":
        await this.call("swap_turn", { chore, date, restore: true });
        break;
      case "done":
      case "reopen":
        await this.call("set_chore_done", { chore, date, done: action === "done" });
        break;
    }
    this._edit = null;
    this.refresh();
  }
}
