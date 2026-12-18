"""Ажил 5в: k-anonymity тайлан. Ажиллуулах: python3 kanon_report.py staff.csv"""
import sys
from collections import Counter
from check_staff import load, k_anonymity

rows = load(sys.argv[1])
total = len(rows)
variants = [
    ("unit_id + job_title + education (үндсэн)", ("unit_id", "job_title", "education")),
    ("unit_id + job_title (education-гүй)", ("unit_id", "job_title")),
    ("job_title + education (unit_id-гүй)", ("job_title", "education")),
    ("job_title (ганц багана)", ("job_title",)),
]
print(f"Нийт {total} мөр\n")
for label, qi in variants:
    k1 = k_anonymity(rows, qi)
    groups = Counter(tuple(r[c] for c in qi) for _, r in rows)
    smallest = min(groups.values())
    print(f"{label}")
    print(f"  ялгаатай хослол: {len(groups)}, хамгийн бага бүлэг: {smallest}, k=1 мөр: {len(k1)} ({100 * len(k1) / total:.1f}%)")
print()
main = k_anonymity(rows)
print("Үндсэн хослолын k=1 мөрийн эхний 10 дугаар:", main[:10])
