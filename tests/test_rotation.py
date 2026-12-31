"""Calcolo dei turni."""
from datetime import date, timedelta

from custom_components.familyboard.rotation import Chore

MONDAY = date(2027, 1, 4)


def chore(**kw) -> Chore:
    base = dict(
        id="x", name="x", icon="", weekdays=tuple(range(7)), teams=(("a",), ("b",)),
        rotation="each_time", rotation_weeks=1, repeat_weeks=1, start=MONDAY,
    )
    return Chore(**{**base, **kw})


def turns(c: Chore, days: int) -> str:
    """Una lettera per giorno, '-' se il compito non è previsto."""
    all_days = (c.start + timedelta(days=i) for i in range(days))
    return "".join("ABCD"[c.team_index(d)] if c.is_due(d) else "-" for d in all_days)


def test_every_day_inverts_each_week():
    assert turns(chore(), 14) == "ABABABA" "BABABAB"


def test_selected_days():
    assert turns(chore(weekdays=(0, 2, 4)), 14) == "A-B-A--" "B-A-B--"


def test_start_midweek_begins_with_first_team():
    thursday = MONDAY + timedelta(days=3)
    assert turns(chore(start=thursday), 6) == "ABABAB"
    # Inizio in un giorno non previsto: il primo turno resta della prima squadra
    assert turns(chore(start=thursday, weekdays=(0, 5)), 12) == "--A-B----A-B"


def test_rotation_by_weeks():
    assert turns(chore(rotation="weeks", weekdays=(0,)), 21) == "A------B------A------"
    assert turns(chore(rotation="weeks", rotation_weeks=2, weekdays=(0,)), 28)[::7] == "AABB"


def test_every_other_week_still_rotates():
    assert turns(chore(rotation="weeks", repeat_weeks=2, weekdays=(0,)), 35)[::7] == "A-B-A"
    assert turns(chore(repeat_weeks=2, weekdays=(0,)), 35)[::7] == "A-B-A"


def test_single_team_and_before_start():
    assert turns(chore(teams=(("a",),)), 7) == "AAAAAAA"
    assert not chore().is_due(MONDAY - timedelta(days=1))


def test_matches_naive_count():
    """Confronto con il conteggio giorno per giorno su molte combinazioni."""
    for offset in range(7):
        for repeat in (1, 2, 3):
            for days in ((0, 1, 5), (2,), (0, 6), tuple(range(7))):
                c = chore(
                    start=MONDAY + timedelta(days=offset), weekdays=days,
                    repeat_weeks=repeat, teams=(("a",), ("b",), ("c",)),
                )
                first = None
                count = 0
                for i in range(120):
                    day = c.start + timedelta(days=i)
                    if not c.is_due(day):
                        continue
                    if first is None:
                        first = c.team_index(day)
                    assert c.team_index(day) == (first + count) % 3
                    count += 1
                assert first == 0
