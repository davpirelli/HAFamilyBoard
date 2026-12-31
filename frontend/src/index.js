import { registerCard } from "./base-card.js";
import { StarsCard } from "./stars-card.js";
import { TodayCard } from "./today-card.js";
import { WeekCard } from "./week-card.js";

/**
 * All'avvio Home Assistant può sostituire window.customElements: una card registrata
 * prima andrebbe persa. Si aspetta quindi che l'app sia definita (al massimo 10 secondi).
 */
async function appReady() {
  for (let i = 0; i < 100 && !window.customElements.get("home-assistant"); i++)
    await new Promise((resolve) => setTimeout(resolve, 100));
}

// L'attesa è a livello di modulo: Lovelace disegna la dashboard solo a card registrate
await appReady();
registerCard("familyboard-today-card", TodayCard, "FamilyBoard Today", "todayDescription");
registerCard("familyboard-week-card", WeekCard, "FamilyBoard Week", "weekDescription");
registerCard("familyboard-stars-card", StarsCard, "FamilyBoard Stars", "starsDescription");
// Ricostruisce le card già disegnate prima della registrazione
window.dispatchEvent(new Event("ll-rebuild"));
