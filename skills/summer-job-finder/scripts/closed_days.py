#!/usr/bin/env python3
"""Days when nobody at the university reads email: the year-end break and the main national holidays.

  closed_days.py COUNTRY [YEAR]      lists them, to check or to tell the person

Regional days, exam weeks and moon-calendar holidays (Lunar New Year, Eid, Matariki) are not here. Give those to
`mailer.py schedule --closed`. Standard library only.
"""
import datetime
import sys

DAY = datetime.timedelta(days=1)
NAMES = {
    "US": "united states|united states of america|usa|us|u.s.|u.s.a.|estados unidos|eua",
    "CA": "canada|canadá", "AU": "australia|austrália", "NZ": "new zealand|nova zelândia",
    "GB": "united kingdom|uk|u.k.|great britain|england|scotland|wales|reino unido|inglaterra|escócia",
    "IE": "ireland|irlanda", "DE": "germany|alemanha", "AT": "austria|áustria", "CH": "switzerland|suíça",
    "FR": "france|frança", "BE": "belgium|bélgica", "NL": "netherlands|the netherlands|holanda|países baixos",
    "ES": "spain|espanha", "PT": "portugal", "IT": "italy|itália", "SE": "sweden|suécia", "NO": "norway|noruega",
    "DK": "denmark|dinamarca", "FI": "finland|finlândia", "JP": "japan|japão", "ZA": "south africa|áfrica do sul",
}
CODES = {name: code for code, names in NAMES.items() for name in names.split("|")}
# No break around Christmas: only 1 January.
NO_CHRISTMAS = set("china|china-mainland|china-hong kong|china-taiwan|taiwan|south korea|korea|republic of korea|coreia do sul|"
                   "israel|turkey|türkiye|turquia|saudi arabia|arábia saudita|united arab emirates|"
                   "emirados árabes unidos|qatar|catar|iran|irã|egypt|egito|pakistan|paquistão|india|índia|"
                   "singapore|singapura|malaysia|malásia|thailand|tailândia|vietnam|vietnã|indonesia|indonésia".split("|"))

# Same date every year.
FIXED = {
    "US": "06-19 07-04 11-11", "CA": "07-01 09-30 11-11", "GB": "", "IE": "03-17", "AU": "01-26 04-25",
    "NZ": "02-06 04-25", "DE": "05-01 10-03", "AT": "01-06 05-01 08-15 10-26 11-01 12-08", "CH": "05-01 08-01",
    "FR": "05-01 05-08 07-14 08-15 11-01 11-11", "BE": "05-01 07-21 08-15 11-01 11-11", "NL": "04-27",
    "ES": "01-06 05-01 08-15 10-12 11-01 12-06 12-08", "PT": "04-25 05-01 06-10 08-15 10-05 11-01 12-01 12-08",
    "IT": "01-06 04-25 05-01 06-02 08-15 10-04 11-01 12-08", "SE": "01-06 05-01 06-06", "NO": "05-01 05-17", "DK": "06-05",
    "FI": "01-06 05-01 12-06", "ZA": "03-21 04-27 05-01 06-16 08-09 09-24 12-16",
    "JP": "02-11 02-23 04-29 05-03 05-04 05-05 08-11 11-03 11-23",
}
# (month, which Monday; -1 is the last). Counted from Easter Sunday in EASTER.
MONDAYS = {
    "US": [(1, 3), (2, 3), (5, -1), (9, 1)], "CA": [(2, 3), (8, 1), (9, 1), (10, 2)], "GB": [(5, 1), (5, -1), (8, -1)],
    "IE": [(2, 1), (5, 1), (6, 1), (8, 1), (10, -1)], "AU": [(6, 2)], "NZ": [(6, 1), (10, 4)],
    "JP": [(1, 2), (7, 3), (9, 3), (10, 2)],
}
EASTER = {
    "CA": [-2], "GB": [-2, 1], "IE": [-2, 1], "AU": [-2, 1], "NZ": [-2, 1], "DE": [-2, 1, 39, 50], "AT": [1, 39, 50, 60],
    "CH": [-2, 1, 39, 50], "FR": [1, 39, 50], "BE": [1, 39, 50], "NL": [-2, 1, 39, 50], "ES": [-2], "PT": [-2, 60],
    "IT": [1], "SE": [-2, 1, 39], "NO": [-3, -2, 1, 39, 50], "DK": [-3, -2, 1, 39, 50], "FI": [-2, 1, 39], "ZA": [-2, 1],
}


def easter(year):
    """Easter Sunday (Gregorian), by the anonymous algorithm."""
    a, b, c = year % 19, year // 100, year % 100
    h = (19 * a + b - b // 4 - (b - (b + 8) // 25 + 1) // 3 + 15) % 30
    k = (32 + 2 * (b % 4) + 2 * (c // 4) - h - c % 4) % 7
    m = (a + 11 * h + 22 * k) // 451
    n = h + k - 7 * m + 114
    return datetime.date(year, n // 31, n % 31 + 1)


def monday(year, month, which):
    if which > 0:
        first = datetime.date(year, month, 1)
        return first + DAY * (-first.weekday() % 7 + 7 * (which - 1))
    last = datetime.date(year + month // 12, month % 12 + 1, 1) - DAY
    return last - DAY * last.weekday()


def holidays(code, year):
    dates = [datetime.date(year, *map(int, text.split("-"))) for text in FIXED.get(code, "").split()]
    if code == "JP":  # the equinoxes
        k = 0.242194 * (year - 1980) - (year - 1980) // 4
        dates += [datetime.date(year, 3, int(20.8431 + k)), datetime.date(year, 9, int(23.2488 + k))]
    out = set(dates)
    for day in dates:
        if day.weekday() == 6 and code in ("US", "AU", "NZ", "IE", "ZA", "JP", "CA"):
            day += DAY
            while day in out:
                day += DAY
            out.add(day)
        elif day.weekday() == 5 and code in ("US", "AU", "NZ", "CA"):
            out.add(day - DAY if code == "US" else day + 2 * DAY)
    out |= {monday(year, *m) for m in MONDAYS.get(code, [])}
    out |= {easter(year) + DAY * n for n in EASTER.get(code, [])}
    if code == "US":  # Thanksgiving and the Friday after it
        first = datetime.date(year, 11, 1)
        thursday = first + DAY * ((3 - first.weekday()) % 7 + 21)
        out |= {thursday, thursday + DAY}
    if code == "CA":  # Victoria Day: the Monday before 25 May
        day = datetime.date(year, 5, 24)
        out.add(day - DAY * day.weekday())
    if code in ("SE", "FI"):  # Midsummer Eve: the Friday between 19 and 25 June
        day = datetime.date(year, 6, 19)
        out.add(day + DAY * ((4 - day.weekday()) % 7))
    return out


def known(country):
    """Is there a holiday list for this country, and not only the year-end break?"""
    return country.strip().lower() in CODES


def closed(country, day):
    """Why the university is probably closed on this day, or ''."""
    name = country.strip().lower()
    code, when = CODES.get(name), (day.month, day.day)
    if name in NO_CHRISTMAS:
        return "New Year's Day" if when == (1, 1) else ""
    if code == "JP":
        if when >= (12, 28) or when <= (1, 3):
            return "New Year break"
    elif when >= (12, 21) or when <= (1, 3):
        return "year-end break"
    return "public holiday" if code and day in holidays(code, day.year) else ""


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    if not known(sys.argv[1]):
        print(f"No holiday list for {sys.argv[1]}: only the year-end days are kept free. Look its holidays up.")
    today = datetime.date(int(sys.argv[2]), 1, 1) if len(sys.argv) > 2 else datetime.date.today()
    for i in range(365):
        d = today + DAY * i
        if closed(sys.argv[1], d) and d.weekday() < 5:
            print(d, d.strftime("%a"), closed(sys.argv[1], d))
