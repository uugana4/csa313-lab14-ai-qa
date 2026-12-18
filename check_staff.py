#!/usr/bin/env python3
"""
Лаб 14, Ажил 5: өгөгдлийн чанарын дүрэмд суурилсан шалгалт.

Ажиллуулах:  python3 check_staff.py staff.csv units.csv
Спецификаци: DATA_DICTIONARY.md

Функц бүр [(мөрийн_дугаар, шалтгаан), ...] жагсаалт буцаана.
Шалтгаан нь богино дүрмийн код байна (жишээ: "U1" эсвэл "U1 яг ижил мөр").
Нэг мөр нэг хэмжүүрт хэд хэдэн шалтгаантай байж болно. ДҮГНЭЛТ хэсэгт мөрийг
нэг л удаа тоолно.

Зөвхөн Python стандарт сан хэрэглэхэд хангалттай (csv, re, datetime, collections).
"""
import csv
import re
import sys
from collections import Counter
from datetime import date

AS_OF = date(2026, 9, 1)
STALE_BEFORE = date(2024, 9, 1)  # as-of - 2 жил (DATA_DICTIONARY.md)

REQUIRED = ("staff_id", "lastname", "firstname", "unit_id", "unit_name",
            "job_title", "education", "email", "hire_date", "updated_at")
OPTIONAL = ("ext_phone", "room")
JOB_TITLES = {"Профессор", "Дэд профессор", "Ахлах багш", "Багш", "Туслах багш",
              "Мэргэжилтэн", "Ахлах мэргэжилтэн", "Нягтлан бодогч", "Номын санч",
              "Инженер", "Менежер"}
EDUCATIONS = {"Бакалавр", "Магистр", "Доктор"}

PLACEHOLDERS = {"", "-", "0", "мэдээлэл байхгүй"}
# "байхгvй" гэх мэт латин үсгээр хуурамчаар бичсэн орлуулагчийг таних
LOOKALIKE = str.maketrans({"v": "ү", "a": "а", "e": "е", "o": "о",
                           "p": "р", "c": "с", "x": "х", "y": "у"})
EMAIL_RE = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")


def is_placeholder(value):
    """Хоосон, зөвхөн зай, '-', '0', 'мэдээлэл байхгүй' (латин look-alike-тай ч)."""
    return value.strip().lower().translate(LOOKALIKE) in PLACEHOLDERS


def present(value):
    return not is_placeholder(value)


def parse_date(value):
    """YYYY-MM-DD бол date, үгүй бол None."""
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


def load(path):
    """CSV-г [(мөрийн_дугаар, dict), ...] болгоно. Толгой = 1-р мөр."""
    with open(path, encoding="utf-8", newline="") as f:
        return [(n, r) for n, r in enumerate(csv.DictReader(f), start=2)]


# ------------------------------------------------------------------ Uniqueness
def check_uniqueness(rows):
    """U1: яг ижил мөр. U2: нэг staff_id өөр овог/нэртэй хүнд олгогдсон (доод мөр)."""
    found = []
    seen = set()
    owner = {}  # staff_id -> (lastname, firstname) анх олгогдсон хүн
    for n, r in rows:
        key = tuple(r.values())
        if key in seen:
            found.append((n, "U1 яг ижил мөр"))
        seen.add(key)

        sid = r["staff_id"]
        if present(sid):
            person = (r["lastname"], r["firstname"])
            if sid not in owner:
                owner[sid] = person
            elif owner[sid] != person:
                found.append((n, "U2 staff_id өөр хүнд олгогдсон"))
    return found


# ------------------------------------------------------------------ Completeness
def check_completeness(rows):
    """C1: заавал талбар хоосон/орлуулагч. C2: сонголтот талбарт орлуулагч утга."""
    found = []
    for n, r in rows:
        for col in REQUIRED:
            if is_placeholder(r[col]):
                found.append((n, f"C1 {col} хоосон/орлуулагч ({r[col]!r})"))
        for col in OPTIONAL:
            # ЦЭВЭР хоосон сонголтот талбар зөрчил биш; орлуулагч утга л зөрчил
            if r[col] != "" and is_placeholder(r[col]):
                found.append((n, f"C2 {col} орлуулагч утга ({r[col]!r})"))
    return found


# ------------------------------------------------------------------ Validity
def check_validity(rows):
    """V1-V7. Утга БАЙГАА (орлуулагч биш) үед л формат шалгана."""
    found = []
    for n, r in rows:
        if present(r["staff_id"]) and not re.fullmatch(r"S\d{5}", r["staff_id"]):
            found.append((n, f"V1 staff_id формат ({r['staff_id']!r})"))

        email = r["email"]
        if present(email):
            parts = [p for p in re.split(r"[;,\s]+", email.strip()) if p]
            if len(parts) > 1:
                found.append((n, f"V3 нэг нүдэнд олон имэйл ({email!r})"))
            elif not EMAIL_RE.fullmatch(parts[0]):
                found.append((n, f"V2 имэйл формат ({email!r})"))

        for col in ("hire_date", "updated_at"):
            if present(r[col]) and parse_date(r[col]) is None:
                found.append((n, f"V4 {col} огнооны формат ({r[col]!r})"))
        hire = parse_date(r["hire_date"])
        if hire is not None and hire > AS_OF:
            found.append((n, f"V5 hire_date as-of ({AS_OF})-оос хойш ({r['hire_date']})"))

        phone = r["ext_phone"]
        if present(phone) and not re.fullmatch(r"\d{4}", phone):
            found.append((n, f"V6 ext_phone 4 орон биш ({phone!r})"))
        room = r["room"]
        if present(room) and not re.fullmatch(r"\d{3}[а-яёөү]?", room):
            found.append((n, f"V7 room формат ({room!r})"))
    return found


# ------------------------------------------------------------------ Consistency
def check_consistency(rows):
    """N1: нэрэнд латин үсэг. N2: нэрэнд зай. N3: job_title жагсаалтаас гадуур. N4: education."""
    found = []
    for n, r in rows:
        for col in ("lastname", "firstname"):
            v = r[col]
            if not present(v):
                continue
            if re.search(r"[A-Za-z]", v):
                found.append((n, f"N1 {col} латин үсэгтэй ({v!r})"))
            if re.search(r"\s", v):
                found.append((n, f"N2 {col} илүү зайтай ({v!r})"))
        if present(r["job_title"]) and r["job_title"] not in JOB_TITLES:
            found.append((n, f"N3 job_title жагсаалтаас гадуур ({r['job_title']!r})"))
        if present(r["education"]) and r["education"] not in EDUCATIONS:
            found.append((n, f"N4 education жагсаалтаас гадуур ({r['education']!r})"))
    return found


# ------------------------------------------------------------------ Accuracy
def check_accuracy(rows, units):
    """A1: unit_id units.csv-д байхгүй. A2: unit_name лавлахтай яг таарахгүй."""
    found = []
    for n, r in rows:
        uid = r["unit_id"]
        if not present(uid):
            continue
        if uid not in units:
            found.append((n, f"A1 unit_id лавлахад байхгүй ({uid!r})"))
        elif present(r["unit_name"]) and r["unit_name"] != units[uid]:
            found.append((n, f"A2 unit_name таарахгүй ({uid}: {r['unit_name']!r} != {units[uid]!r})"))
    return found


# ------------------------------------------------------------------ Timeliness
def check_timeliness(rows):
    """T1: updated_at < 2024-09-01 (as-of-оос 2 жилээс илүү өмнө)."""
    found = []
    for n, r in rows:
        updated = parse_date(r["updated_at"])
        if updated is not None and updated < STALE_BEFORE:
            found.append((n, f"T1 хуучирсан бичлэг (updated_at={r['updated_at']})"))
    return found


# ------------------------------------------------------------------ De-identification
def k_anonymity(rows, qi=("unit_id", "job_title", "education")):
    """Хагас таниулагч (qi) хослол нь ГАНЦХАН мөрт таарч буй (k=1) мөрийн дугаарууд."""
    counts = Counter(tuple(r[c] for c in qi) for _, r in rows)
    return [n for n, r in rows if counts[tuple(r[c] for c in qi)] == 1]


# ======================================================== өөрчлөх шаардлагагүй
DIMENSIONS = [
    ("Uniqueness", check_uniqueness), ("Completeness", check_completeness),
    ("Validity", check_validity), ("Consistency", check_consistency),
    ("Accuracy", check_accuracy), ("Timeliness", check_timeliness),
]


def run(staff_path, units_path):
    rows = load(staff_path)
    units = {r["unit_id"]: r["unit_name"] for _, r in load(units_path)}
    total, summary = len(rows), {}
    for dim, fn in DIMENSIONS:
        found = fn(rows, units) if dim == "Accuracy" else fn(rows)
        print(f"\n== {dim} ==")
        for n, why in found:
            print(f"  Мөр {n}: {why}")
        summary[dim] = len({n for n, _ in found})
    print(f"\nДҮГНЭЛТ (нийт {total} мөр)")
    print(f"{'Хэмжүүр':<14}{'Зөрчилтэй мөр':>15}{'Оноо':>9}")
    for dim, _ in DIMENSIONS:
        b = summary[dim]
        print(f"{dim:<14}{b:>15}{100 * (total - b) / total:>8.1f}%")
    print(f"\nk-anonymity (unit_id, job_title, education): ганц таарах (k=1) мөр — {len(k_anonymity(rows))}")
    return summary


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Хэрэглээ: python3 check_staff.py staff.csv units.csv")
    run(sys.argv[1], sys.argv[2])
