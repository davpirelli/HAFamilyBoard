"""Costanti di FamilyBoard."""
from __future__ import annotations

DOMAIN = "familyboard"

STORAGE_KEY = "familyboard.{}"
STORAGE_VERSION = 1
# Giorni di storico conservati per compiti completati e turni scambiati
KEEP_DAYS = 60
# Movimenti di stelline conservati per ogni bambino
KEEP_HISTORY = 50

# Tipi di subentry
SUBENTRY_CHORE = "chore"
SUBENTRY_CHILD = "child"

# Opzioni generali
CONF_PARENTS = "parents"
CONF_MESSAGE_LANGUAGE = "message_language"
LANGUAGE_AUTO = "auto"
CONF_NOTIFY_PERSONS = "notify_persons"
CONF_NOTIFY_ENTITIES = "notify_entities"

# PIN per le stelline
CONF_PIN = "pin"
PIN_MAX_ATTEMPTS = 5
PIN_LOCK_SECONDS = 300

# Annunci vocali
CONF_TTS_ENGINE = "tts_engine"
CONF_SPEAKERS = "speakers"
CONF_ANNOUNCE_TIME = "announce_time"
CONF_ANNOUNCE_EVENTS = "announce_events"

# Attività
CONF_WEEKDAYS = "weekdays"
CONF_TEAMS = "teams"
MAX_TEAMS = 4
CONF_ROTATION = "rotation"
CONF_ROTATION_WEEKS = "rotation_weeks"
CONF_REPEAT_WEEKS = "repeat_weeks"
CONF_START_DATE = "start_date"
CONF_REMINDER = "reminder"

# Ordine = date.weekday()
WEEKDAYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
ROTATION_EACH_TIME = "each_time"
ROTATION_WEEKS = "weeks"

# Stelline
CONF_PERSON = "person"
CONF_MAX_STARS = "max_stars"
CONF_REWARD = "reward"
DEFAULT_MAX_STARS = 10

# Eventi: sul bus hanno prefisso "familyboard_"
EVENT_CHORE_COMPLETED = "chore_completed"
EVENT_CHORE_REOPENED = "chore_reopened"
EVENT_TURN_SWAPPED = "turn_swapped"
EVENT_STAR_ADDED = "star_added"
EVENT_STAR_REMOVED = "star_removed"
EVENT_REWARD_REACHED = "reward_reached"
EVENT_REWARD_REDEEMED = "reward_redeemed"
EVENT_TYPES = [
    EVENT_CHORE_COMPLETED,
    EVENT_CHORE_REOPENED,
    EVENT_TURN_SWAPPED,
    EVENT_STAR_ADDED,
    EVENT_STAR_REMOVED,
    EVENT_REWARD_REACHED,
    EVENT_REWARD_REDEEMED,
]

SIGNAL_UPDATE = "familyboard_update"
SIGNAL_EVENT = "familyboard_event"

# Prefisso del pulsante "Fatto" nelle notifiche: FAMILYBOARD_DONE:<id attività>:<data>
ACTION_DONE = "FAMILYBOARD_DONE"
