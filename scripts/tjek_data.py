#!/usr/bin/env python3
"""Tjekker data/ (sager, skolebestyrelsens referater, principper, links og forsiden), før siderne bygges.

Ud over format tjekkes ordvalg (skolebestyrelsen, ingen forkortelser), "kind" pr. afsender,
rækkefølge, kommende møder, der er afholdt, og at samme referatpunkt har samme "kind" i alle sager.

Brug:
    python3 scripts/tjek_data.py

Skriver hver fejl på dansk med sag og felt, og afslutter med kode 1, hvis der er fejl.
Kører også automatisk på GitHub ved hvert push og hver pull request.
"""

import datetime
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATUSES = {"åben", "afgjort"}
ID_PATTERN = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


def is_date(value):
    try:
        datetime.date.fromisoformat(value)
    except (TypeError, ValueError):
        return False
    return bool(re.fullmatch(r"\d{4}-\d{2}-\d{2}", value))


def is_url(value):
    return isinstance(value, str) and value.startswith("https://")


def load(name, errors):
    path = ROOT / "data" / name
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        errors.append(f"data/{name}, linje {error.lineno}, kolonne {error.colno}: ugyldig JSON ({error.msg}). Tjek kommaer og anførselstegn.")
        return None


def validate_cases(data, errors):
    first_last = data.get("referater_fra_til")
    if not (isinstance(first_last, list) and len(first_last) == 2 and all(is_date(d) for d in first_last)):
        errors.append('"referater_fra_til" skal være to datoer som ["ÅÅÅÅ-MM-DD", "ÅÅÅÅ-MM-DD"].')
    if not is_date(data.get("opdateret")):
        errors.append('"opdateret" skal være en dato som "ÅÅÅÅ-MM-DD".')
    slugs = {topic.get("slug") for topic in data.get("temaer", [])}
    seen_ids = set()
    for index, case in enumerate(data.get("sager", []), start=1):
        case_id = case.get("id") or f"sag nr. {index}"
        where = f"Sag {case_id}"
        if not isinstance(case.get("id"), str) or not ID_PATTERN.match(case["id"]):
            errors.append(f'{where}: "id" må kun indeholde små bogstaver, tal og bindestreg.')
        elif case["id"] in seen_ids:
            errors.append(f'{where}: "id" findes allerede.')
        seen_ids.add(case.get("id"))
        if case.get("status") not in STATUSES:
            errors.append(f'{where}: "status" er "{case.get("status")}", men skal være "åben" eller "afgjort".')
        if case.get("topic") not in slugs:
            errors.append(f'{where}: "topic" er "{case.get("topic")}", men skal være et af: {", ".join(sorted(slugs))}.')
        for field in ("t", "lead"):
            if not isinstance(case.get(field), str) or not case[field].strip():
                errors.append(f'{where}: "{field}" mangler.')
        events = case.get("events")
        if not isinstance(events, list) or not events:
            errors.append(f'{where}: "events" skal være en liste med mindst én hændelse.')
            continue
        for number, event in enumerate(events, start=1):
            at = f"{where}, hændelse {number}"
            if not is_date(event.get("d")):
                errors.append(f'{at}: "d" er "{event.get("d")}", men skal være en dato som "ÅÅÅÅ-MM-DD".')
            for field in ("src", "kind", "t", "x"):
                if not isinstance(event.get(field), str) or not event[field].strip():
                    errors.append(f'{at}: "{field}" mangler.')
            links = event.get("links")
            if not isinstance(links, list) or not links:
                errors.append(f'{at}: "links" skal have mindst ét link som ["Tekst", "https://…"].')
                continue
            for link in links:
                if not (isinstance(link, list) and len(link) == 2 and isinstance(link[0], str) and is_url(link[1])):
                    errors.append(f'{at}: linket {json.dumps(link, ensure_ascii=False)} skal være ["Tekst", "https://…"].')


def validate_links(groups, errors):
    for group in groups:
        name = group.get("group", "?")
        for link in group.get("links", []):
            if not isinstance(link.get("title"), str) or not is_url(link.get("url")):
                errors.append(f'data/links.json, gruppe "{name}": hvert link skal have "title" og en "url", der starter med https://.')


BOARD_KINDS = {"Orientering", "Drøftet", "Besluttet", "Høringssvar", "Udsat"}
COUNCIL_KINDS = {"Orientering", "Anbefaling", "Beslutning", "Høring", "Udsat", "Kommende"}
FORBIDDEN_WORDS = [
    (re.compile(r"\bSB\b|\bSB-"), '"SB" – skriv "skolebestyrelsen"'),
    (re.compile(r"\b[Bb]estyrelsen\b"), '"bestyrelsen" – skriv "skolebestyrelsen"'),
    (re.compile(r"[Ss]kolens bestyrelse"), '"skolens bestyrelse" – skriv "skolebestyrelsen"'),
    (re.compile(r"\b(BSU|KB|ØU|MTEU|GE)\b"), "en forkortelse – skriv udvalgets eller myndighedens fulde navn"),
]


def check_wording(text, where, errors):
    for pattern, message in FORBIDDEN_WORDS:
        if isinstance(text, str) and pattern.search(text):
            errors.append(f"{where}: {message}: {text[:80]}")


def validate_case_consistency(data, errors):
    updated = data.get("opdateret", "")
    kinds_by_minutes_point = {}
    for case in data.get("sager", []):
        where = f'Sag {case.get("id")}'
        check_wording(case.get("t"), where, errors)
        check_wording(case.get("lead"), where, errors)
        events = case.get("events", [])
        dates = [event.get("d", "") for event in events]
        if dates != sorted(dates, reverse=True):
            errors.append(f"{where}: hændelserne skal stå med nyeste dato først.")
        for event in events:
            at = f'{where}, {event.get("d")} "{event.get("t")}"'
            check_wording(event.get("t"), at, errors)
            check_wording(event.get("x"), at, errors)
            board = event.get("src") == "Skolebestyrelsen"
            allowed = BOARD_KINDS if board else COUNCIL_KINDS
            if event.get("kind") not in allowed:
                errors.append(f'{at}: "kind" er "{event.get("kind")}", men skal være en af: {", ".join(sorted(allowed))}.')
            if event.get("kind") == "Kommende":
                if case.get("status") == "afgjort":
                    errors.append(f"{at}: en afgjort sag kan ikke have en kommende hændelse.")
                if event.get("d", "") < updated:
                    errors.append(f'{at}: mødet er afholdt (før "opdateret" {updated}). Erstat hændelsen med det, der skete.')
            if board and event.get("links"):
                key = (event.get("d"), event["links"][0][1], event.get("t"))
                kinds_by_minutes_point.setdefault(key, set()).add(event.get("kind"))
    for (date, _, title), kinds in kinds_by_minutes_point.items():
        if len(kinds) > 1:
            errors.append(f'Skolebestyrelsen {date} "{title}": samme punkt har forskellig "kind" i forskellige sager ({", ".join(sorted(kinds))}).')


def validate_minutes(meetings, errors):
    for meeting in meetings:
        for point in meeting.get("points", []):
            where = f'data/skolebestyrelse.json, {meeting.get("date")} "{point.get("title")}"'
            check_wording(point.get("title"), where, errors)
            check_wording(point.get("summary"), where, errors)


def dk_to_iso(value):
    return f"{value[6:10]}-{value[3:5]}-{value[0:2]}"


def validate_overview(text, errors):
    updated = re.search(r"Opdateret (\d{2}-\d{2}-\d{4})", text)
    updated_iso = dk_to_iso(updated.group(1)) if updated else ""
    sections = re.split(r"^## ", text, flags=re.M)
    for section in sections[1:]:
        name = section.splitlines()[0].strip()
        dates = [dk_to_iso(m) for m in re.findall(r"^\| \[?(\d{2}-\d{2}-\d{4})", section, flags=re.M)]
        where = f'data/overblik.md, "{name}"'
        if name == "Kommende møder":
            if dates != sorted(dates):
                errors.append(f"{where}: første møde skal stå øverst.")
            for date in dates:
                if date < updated_iso:
                    errors.append(f"{where}: mødet {date} er afholdt. Fjern det, og flyt sagen, hvis den er afgjort.")
        elif dates != sorted(dates, reverse=True):
            errors.append(f"{where}: nyeste dato skal stå øverst.")
        for line in section.splitlines():
            if line.startswith("| ["):
                check_wording(re.sub(r"\(https?://[^)]*\)", "", line), where, errors)


PRINCIPLE_STATUSES = {"vedtaget", "under arbejde", "gældende", "udkast", "mangler"}


def validate_principles(data, errors):
    if not is_url(data.get("mappe")):
        errors.append('data/principper.json: "mappe" skal være et link, der starter med https://.')
    for link in data.get("krav", []):
        if not (isinstance(link, list) and len(link) == 2 and isinstance(link[0], str) and is_url(link[1])):
            errors.append('data/principper.json: hvert link i "krav" skal være ["tekst", "https://…"].')
    for principle in data.get("principper", []):
        name = principle.get("t", "?")
        if not isinstance(principle.get("t"), str) or not isinstance(principle.get("x"), str):
            errors.append(f'data/principper.json, "{name}": skal have "t" og "x".')
        if principle.get("status") not in PRINCIPLE_STATUSES:
            errors.append(f'data/principper.json, "{name}": "status" skal være en af {", ".join(sorted(PRINCIPLE_STATUSES))}.')
        if principle.get("dato") is not None and not is_date(principle.get("dato")):
            errors.append(f'data/principper.json, "{name}": "dato" skal være ÅÅÅÅ-MM-DD eller null.')
        for link in principle.get("grundlag", []):
            if not (isinstance(link, list) and len(link) == 2 and isinstance(link[0], str) and is_url(link[1])):
                errors.append(f'data/principper.json, "{name}": hvert link i "grundlag" skal være ["tekst", "https://…"].')
        if principle.get("status") == "udkast" and principle.get("links"):
            errors.append(f'data/principper.json, "{name}": udkast må ikke have links.')
        for link in principle.get("links", []):
            if not (isinstance(link, list) and len(link) == 2 and isinstance(link[0], str) and is_url(link[1])):
                errors.append(f'data/principper.json, "{name}": hvert link skal være ["tekst", "https://…"].')


def main():
    errors = []
    cases = load("sager.json", errors)
    links = load("links.json", errors)
    principles = load("principper.json", errors)
    minutes = load("skolebestyrelse.json", errors)
    if cases is not None:
        validate_cases(cases, errors)
        validate_case_consistency(cases, errors)
    if minutes is not None:
        validate_minutes(minutes, errors)
    validate_overview((ROOT / "data" / "overblik.md").read_text(encoding="utf-8"), errors)
    if links is not None:
        validate_links(links, errors)
    if principles is not None:
        validate_principles(principles, errors)
    if errors:
        print(f"{len(errors)} fejl i data:")
        for error in errors:
            print(f"- {error}")
        return 1
    print("Data er i orden.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
