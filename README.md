<img src="custom_components/familyboard/brand/icon.png" alt="" width="96">

# FamilyBoard

Chores in turns and stars for kids, in Home Assistant.

- **Chores**: choose the days, the teams (one or more people each) and how turns rotate.
- **Stars**: parents give or take stars; when the maximum is reached, the child gets the reward.

<img src="assets/week.png" alt="Week card: seven days with the chores and who does them" width="800">

| Today | Stars | Change a turn |
|:---:|:---:|:---:|
| <img src="assets/today.png" alt="Today card: chores, people on duty and a preview of tomorrow" width="260"> | <img src="assets/stars.png" alt="Stars card: stars and reward of each child" width="260"> | <img src="assets/week-mobile.png" alt="Week card on a phone, choosing who does a chore on one day" width="260"> |

Requires Home Assistant 2025.4 or later. Interface in English and Italian.

## Installation

1. In HACS, open **Custom repositories** and add this repository as an *Integration*.
2. Download **FamilyBoard** and restart Home Assistant.
3. Go to **Settings > Devices & services > Add integration** and search for **FamilyBoard**.
4. Choose the parents. Each one needs a Home Assistant user linked to their person.

5. Reload the browser page (in the Companion app, close and reopen it), otherwise the cards show
   *Custom element not found*.

From the integration page, use **Add chore** and **Add child**.

## Chores

| Field | Meaning |
|---|---|
| Days of the week | One, some or all |
| Team 1 to 4 | The people who do the chore together. With a single team there is no rotation |
| When the turn changes | Every time, or after a number of weeks |
| Repeat every (weeks) | 1 = every week, 2 = every other week |
| Start date | Team 1 has the first turn from this date |
| Reminder time | Optional; sent only if the chore is not done yet |

Example: dishes every day, team 1 Dad + Emma, team 2 Mum + Luca, turn changing every time.
A week has seven days, so the days swap by themselves the following week.

Turns are calculated from the start date, so restarts never shift them. Editing the days, teams or
start date recalculates them.

## Cards

All cards are in the card picker and need no options.

```yaml
type: custom:familyboard-week-card
```

```yaml
type: custom:familyboard-today-card
show_tomorrow: true
```

```yaml
type: custom:familyboard-stars-card
entities: # optional, default: all children
  - sensor.familyboard_stars_luca
```

In the week card, tap a chore to change who does it **on that day only**; the rotation does not change.
The today card does the same with the arrows button. *Back to the normal turn* undoes the change.

If your dashboard resources are managed in YAML, the cards are still loaded automatically.

## Who can do what

- Anyone can mark a chore as done or change a turn.
- Without a PIN, only parents can change stars. Home Assistant checks the user, not just the card.
- With a PIN, anyone who knows it can change stars, whichever user is logged in.
- Automations can also change stars.
- On a shared tablet, set a PIN in **Configure > PIN for stars**. The card remembers it for one minute.
  After five wrong attempts it is locked for five minutes. With a PIN, stars can be changed from the
  card and from automations, not from actions run by a user.
- The PIN keeps children away from the stars; it is stored unencrypted in the Home Assistant
  configuration, so do not reuse an important one.

## Entities

| Entity | Content |
|---|---|
| `sensor.familyboard_today` | Chores left today; details in the attributes |
| `sensor.familyboard_stars_<name>` | Stars of each child, with recent history |
| `calendar.familyboard_chores` | Current and future turns |
| `event.familyboard_activity` | Latest activity |

## Actions

| Action | Fields |
|---|---|
| `familyboard.set_chore_done` | `chore`, `done`, `date` |
| `familyboard.swap_turn` | `chore`, `date`, `persons` (default: next team), `restore` |
| `familyboard.add_star`, `familyboard.remove_star` | `child`, `amount`, `reason` |
| `familyboard.redeem_reward` | `child` |
| `familyboard.announce` | `message` (default: today's remaining chores) |

`chore` accepts the name; `child` accepts the name or the person entity.

## Events

`familyboard_chore_completed`, `familyboard_chore_reopened`, `familyboard_turn_swapped`,
`familyboard_star_added`, `familyboard_star_removed`, `familyboard_reward_reached`,
`familyboard_reward_redeemed`.

```yaml
triggers:
  - trigger: event
    event_type: familyboard_reward_reached
actions:
  - action: light.turn_on
    target:
      entity_id: light.living_room
    data:
      effect: rainbow
```

## Notifications

Reminders go to the people on duty and reward alerts to the parents, through the Companion app on the
devices tracked by each person. Reminders include a **Done** button. You can also add `notify`
entities that receive everything.

Messages use the Home Assistant system language. To change it only here, go to **Configure > Parents
and notifications** (English or Italian).

## Voice announcements

In **Configure > Voice announcements** choose the speakers or Assist satellites. Speakers also need a
text-to-speech voice, which is asked to speak the language of the messages when it supports it. You can have today's chores read at a set time, and reminders and rewards read
aloud too.

## Development

Try the integration in a disposable Home Assistant at http://localhost:8124:

```bash
docker compose -f dev/docker-compose.yml up -d
docker compose -f dev/docker-compose.yml restart   # after changing the code
```

On first access, create your user: it becomes the parent. Mamma, Emma and Luca already exist as
sample people. Then add FamilyBoard from **Settings > Devices & services**.

Build the cards and run the tests:

```bash
cd frontend && npm install && npm run build && cd ..
docker build -f dev/Dockerfile.test -t familyboard-tests dev
docker run --rm -v "$PWD":/app familyboard-tests
```
