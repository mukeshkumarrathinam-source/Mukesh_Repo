"""Count public holidays in Germany for a given year and (optionally) a federal state.

No third-party packages needed. Examples:

    python german_holidays.py                 # current year, nationwide holidays
    python german_holidays.py 2027            # nationwide holidays in 2027
    python german_holidays.py 2027 --state BY # Bavaria in 2027
    python german_holidays.py 2027 --all-states
"""

import argparse
from datetime import date, timedelta

STATES = {
    "BW": "Baden-Württemberg",
    "BY": "Bayern",
    "BE": "Berlin",
    "BB": "Brandenburg",
    "HB": "Bremen",
    "HH": "Hamburg",
    "HE": "Hessen",
    "MV": "Mecklenburg-Vorpommern",
    "NI": "Niedersachsen",
    "NW": "Nordrhein-Westfalen",
    "RP": "Rheinland-Pfalz",
    "SL": "Saarland",
    "SN": "Sachsen",
    "ST": "Sachsen-Anhalt",
    "SH": "Schleswig-Holstein",
    "TH": "Thüringen",
}


def easter_sunday(year: int) -> date:
    """Gregorian Easter Sunday (anonymous Gregorian algorithm)."""
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month, day = divmod(h + l - 7 * m + 114, 31)
    return date(year, month, day + 1)


def german_holidays(year: int, state: str | None = None) -> dict[date, str]:
    """Return {date: name} of public holidays. state=None gives nationwide ones only."""
    easter = easter_sunday(year)
    h = {
        date(year, 1, 1): "Neujahr (New Year's Day)",
        easter - timedelta(days=2): "Karfreitag (Good Friday)",
        easter + timedelta(days=1): "Ostermontag (Easter Monday)",
        date(year, 5, 1): "Tag der Arbeit (Labour Day)",
        easter + timedelta(days=39): "Christi Himmelfahrt (Ascension Day)",
        easter + timedelta(days=50): "Pfingstmontag (Whit Monday)",
        date(year, 10, 3): "Tag der Deutschen Einheit (German Unity Day)",
        date(year, 12, 25): "1. Weihnachtstag (Christmas Day)",
        date(year, 12, 26): "2. Weihnachtstag (Boxing Day)",
    }
    if year == 2017:  # 500th anniversary of the Reformation: one-off nationwide holiday
        h[date(year, 10, 31)] = "Reformationstag (Reformation Day)"

    if state is None:
        return dict(sorted(h.items()))

    s = state.upper()
    if s not in STATES:
        raise ValueError(f"Unknown state code {state!r}. Use one of: {', '.join(STATES)}")

    if s in {"BW", "BY", "ST"}:
        h[date(year, 1, 6)] = "Heilige Drei Könige (Epiphany)"
    if (s == "BE" and year >= 2019) or (s == "MV" and year >= 2023):
        h[date(year, 3, 8)] = "Internationaler Frauentag (International Women's Day)"
    if s == "BB":
        h[easter] = "Ostersonntag (Easter Sunday)"
        h[easter + timedelta(days=49)] = "Pfingstsonntag (Whit Sunday)"
    if s in {"BW", "BY", "HE", "NW", "RP", "SL"}:
        h[easter + timedelta(days=60)] = "Fronleichnam (Corpus Christi)"
    if s == "SL":
        # Also a holiday in Bavaria's predominantly Catholic municipalities (not counted).
        h[date(year, 8, 15)] = "Mariä Himmelfahrt (Assumption Day)"
    if s == "TH" and year >= 2019:
        h[date(year, 9, 20)] = "Weltkindertag (World Children's Day)"
    if s in {"BB", "MV", "SN", "ST", "TH"} or (s in {"HB", "HH", "NI", "SH"} and year >= 2018):
        h[date(year, 10, 31)] = "Reformationstag (Reformation Day)"
    if s in {"BW", "BY", "NW", "RP", "SL"}:
        h[date(year, 11, 1)] = "Allerheiligen (All Saints' Day)"
    if s == "SN":
        # Wednesday before 23 November
        nov23 = date(year, 11, 23)
        h[nov23 - timedelta(days=(nov23.weekday() - 2) % 7 or 7)] = "Buß- und Bettag (Day of Repentance)"

    return dict(sorted(h.items()))


def print_report(year: int, state: str | None) -> None:
    holidays = german_holidays(year, state)
    label = f"{STATES[state.upper()]} ({state.upper()})" if state else "nationwide"
    weekdays = sum(1 for d in holidays if d.weekday() < 5)

    print(f"Public holidays in Germany, {year} - {label}")
    print("-" * 60)
    for d, name in holidays.items():
        print(f"{d:%Y-%m-%d} {d:%a}  {name}")
    print("-" * 60)
    print(f"Total holidays: {len(holidays)}  (on weekdays Mon-Fri: {weekdays})")


def main() -> None:
    parser = argparse.ArgumentParser(description="Count public holidays in Germany.")
    parser.add_argument("year", nargs="?", type=int, default=date.today().year)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--state", help="Federal state code, e.g. BY, NW, BE")
    group.add_argument("--all-states", action="store_true", help="Show count per state")
    args = parser.parse_args()

    if args.all_states:
        print(f"Public holiday count per state, {args.year}")
        print(f"{'Code':<5}{'State':<26}{'Total':>6}{'Mon-Fri':>9}")
        for code, name in STATES.items():
            hol = german_holidays(args.year, code)
            wd = sum(1 for d in hol if d.weekday() < 5)
            print(f"{code:<5}{name:<26}{len(hol):>6}{wd:>9}")
    else:
        print_report(args.year, args.state)


if __name__ == "__main__":
    main()
