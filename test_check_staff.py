"""
Дүрэм бол КОД — тиймээс дүрмийг ч тестлэнэ (Лекц 8).
Хэмжүүр бүрд дор хаяж: нэг "зөрчил олох ёстой" тест, нэг "цэвэр мөрийг
зөрчил гэж тоолохгүй" тест бич (false positive-оос сэргийлнэ).

Ажиллуулах:  pytest -v
"""
from check_staff import (
    check_accuracy, check_completeness, check_consistency, check_timeliness,
    check_uniqueness, check_validity, k_anonymity,
)

UNITS = {"U01": "Компьютерийн ухааны тэнхим", "U02": "Программ хангамжийн тэнхим"}


def row(**kw):
    """Толины бүх дүрмийг хангасан ЦЭВЭР мөр. Шаардлагатай талбараа kw-ээр дар."""
    base = {
        "staff_id": "S10001", "lastname": "Бат", "firstname": "Болд",
        "unit_id": "U01", "unit_name": "Компьютерийн ухааны тэнхим",
        "job_title": "Багш", "education": "Магистр",
        "email": "bold.b@example.edu", "ext_phone": "1234", "room": "304",
        "hire_date": "2015-09-01", "updated_at": "2026-03-01",
    }
    base.update(kw)
    return base


def rows_of(*dicts):
    return [(n, d) for n, d in enumerate(dicts, start=2)]


def test_u1_exact_duplicate_is_found():
    rows = rows_of(row(), row())
    assert [n for n, _ in check_uniqueness(rows)] == [3]


def test_u1_clean_rows_have_no_duplicates():
    rows = rows_of(row(), row(staff_id="S10002", firstname="Сүх", email="sukh.b@example.edu"))
    assert check_uniqueness(rows) == []

# ---------------------------------------------------------------- Uniqueness
def test_u2_same_id_different_person_is_found():
    rows = rows_of(row(), row(lastname="Сүх", firstname="Дорж"))
    found = check_uniqueness(rows)
    assert [(n, why[:2]) for n, why in found] == [(3, "U2")]


def test_u2_same_id_same_person_is_not_u2():
    # staff_id ба нэр ижил, бусад талбар өөр: U1 ч биш, U2 ч биш
    rows = rows_of(row(), row(room="305"))
    assert check_uniqueness(rows) == []


# ---------------------------------------------------------------- Completeness
def test_c1_empty_required_field_is_found():
    found = check_completeness(rows_of(row(email="")))
    assert [(n, why[:2]) for n, why in found] == [(2, "C1")]


def test_c1_placeholder_values_are_found():
    rows = rows_of(row(email="-"), row(email="0"), row(email="   "),
                   row(email="мэдээлэл байхгүй"))
    assert [n for n, _ in check_completeness(rows)] == [2, 3, 4, 5]


def test_c2_latin_lookalike_placeholder_in_room_is_found():
    # "байхгvй": "ү" оронд латин "v"
    found = check_completeness(rows_of(row(room="мэдээлэл байхгvй")))
    assert [(n, why[:2]) for n, why in found] == [(2, "C2")]


def test_c_clean_row_is_not_counted():
    assert check_completeness(rows_of(row())) == []


def test_c_truly_empty_optional_field_is_not_a_violation():
    assert check_completeness(rows_of(row(room="", ext_phone=""))) == []


# ---------------------------------------------------------------- Validity
def test_v2_bad_email_format_is_found():
    found = check_validity(rows_of(row(email="ariunaa.s@@example.edu")))
    assert [(n, why[:2]) for n, why in found] == [(2, "V2")]


def test_v3_two_emails_in_one_cell_is_found():
    found = check_validity(rows_of(row(email="a.b@example.edu; info@example.edu")))
    assert [(n, why[:2]) for n, why in found] == [(2, "V3")]


def test_v_empty_email_is_not_counted_in_validity():
    # хоосон утга = Completeness; Validity-д давхар тоолохгүй
    assert check_validity(rows_of(row(email=""))) == []


def test_v_clean_row_is_not_counted():
    assert check_validity(rows_of(row())) == []


def test_v4_invalid_date_formats_are_found():
    rows = rows_of(row(hire_date="2019/03/15"), row(hire_date="2026-13-01"))
    assert [(n, why[:2]) for n, why in check_validity(rows)] == [(2, "V4"), (3, "V4")]


def test_v5_hire_date_after_as_of_is_found_but_as_of_itself_is_ok():
    rows = rows_of(row(hire_date="2026-09-02"), row(hire_date="2026-09-01"))
    assert [(n, why[:2]) for n, why in check_validity(rows)] == [(2, "V5")]


def test_v6_v7_phone_and_room_formats():
    rows = rows_of(row(ext_phone="123"), row(room="3045"), row(room="321а"))
    found = check_validity(rows)
    assert [(n, why[:2]) for n, why in found] == [(2, "V6"), (3, "V7")]


# ---------------------------------------------------------------- Consistency
def test_n1_latin_letter_in_name_is_found():
    # "Бaт": "a" нь ЛАТИН үсэг (кирилл "а" биш)
    found = check_consistency(rows_of(row(lastname="Бaт")))
    assert [(n, why[:2]) for n, why in found] == [(2, "N1")]


def test_n2_extra_space_in_name_is_found():
    rows = rows_of(row(firstname="Болд "), row(lastname=" Бат"))
    assert [(n, why[:2]) for n, why in check_consistency(rows)] == [(2, "N2"), (3, "N2")]


def test_n4_education_outside_controlled_list_is_found():
    rows = rows_of(row(education="MSc"), row(education="магистр"), row(education="Магистр "))
    assert [n for n, _ in check_consistency(rows)] == [2, 3, 4]


def test_n3_job_title_outside_list_is_found():
    found = check_consistency(rows_of(row(job_title="Директор")))
    assert [(n, why[:2]) for n, why in found] == [(2, "N3")]


def test_n_clean_row_and_hyphenated_name_are_not_counted():
    assert check_consistency(rows_of(row(), row(lastname="Бат-Эрдэнэ"))) == []


# ---------------------------------------------------------------- Accuracy
def test_a1_unknown_unit_id_is_found():
    found = check_accuracy(rows_of(row(unit_id="U99")), UNITS)
    assert [(n, why[:2]) for n, why in found] == [(2, "A1")]


def test_a2_unit_name_mismatch_is_found():
    found = check_accuracy(rows_of(row(unit_name="Математикийн тэнхим")), UNITS)
    assert [(n, why[:2]) for n, why in found] == [(2, "A2")]


def test_a_matching_unit_is_not_counted():
    assert check_accuracy(rows_of(row()), UNITS) == []


# ---------------------------------------------------------------- Timeliness
def test_t1_updated_before_cutoff_is_found():
    found = check_timeliness(rows_of(row(updated_at="2024-08-31")))
    assert [(n, why[:2]) for n, why in found] == [(2, "T1")]


def test_t_boundary_2024_09_01_is_not_stale():
    assert check_timeliness(rows_of(row(updated_at="2024-09-01"))) == []


def test_t_recent_row_is_not_counted():
    assert check_timeliness(rows_of(row())) == []


def test_t_unparsable_date_is_not_counted_as_stale():
    # буруу формат нь Validity-ийн асуудал, Timeliness-д давхар тоолохгүй
    assert check_timeliness(rows_of(row(updated_at="2019/03/15"))) == []


# ---------------------------------------------------------------- k-anonymity
def test_k1_unique_combination_is_found():
    rows = rows_of(row(), row(), row(job_title="Профессор"))
    assert k_anonymity(rows) == [4]


def test_k_shared_combination_is_not_k1():
    assert k_anonymity(rows_of(row(), row(staff_id="S10002"))) == []
