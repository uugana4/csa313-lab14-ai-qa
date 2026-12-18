import csv, sys, re

path = sys.argv[1]
with open(path, newline="", encoding="utf-8") as f:
    rows = list(csv.reader(f))
EXPECTED_HEADER = ["name", "email", "age", "country", "role"]
problems = 0

if rows[0] != EXPECTED_HEADER:
    print(f"Мөр 1: толгой мөр буруу: {rows[0]}")
    problems += 1

if len(rows) - 1 != 20:
    print(f"Өгөгдлийн мөрийн тоо {len(rows) - 1}, хүлээгдэх 20")
    problems += 1
seen = set()
for n, row in enumerate(rows[1:], start=2):
    if len(row) != 5:
        print(f"Мөр {n}: баганын тоо {len(row)}, хүлээгдэх 5")
        problems += 1
        continue

    for col, cell in zip(EXPECTED_HEADER, row):
        if cell.strip() == "":
            print(f"Мөр {n}: хоосон талбар ({col})")
            problems += 1

    email = row[1].strip()
    if email:
        if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
            print(f"Мөр {n}: имэйлийн формат буруу ({email})")
            problems += 1
        if email in seen:
            print(f"Мөр {n}: давхардсан имэйл ({email})")
            problems += 1
        else:
            seen.add(email)

    age_text = row[2].strip()
    if age_text:
        try:
            age = int(age_text)
        except ValueError:
            print(f"Мөр {n}: нас тоо биш ({age_text})")
            problems += 1
        else:
            if not 0 < age < 120:
                print(f"Мөр {n}: насны муж зөрчсөн ({age})")
                problems += 1
print(f"Нийт асуудал: {problems}")
sys.exit(1 if problems else 0)
