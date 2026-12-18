"""validators модулийн pytest тестүүд."""
import pytest

import validators


# ---------------------------------------------------------------------------
# is_valid_email
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "email",
    [
        "user@example.com",
        "first.last@example.org",
        "a@b",                      # хамгийн богино "хүчинтэй" хэлбэр (модуль зөвхөн "@"-г шалгадаг)
        "@",                        # зөвхөн "@" тэмдэгт
        "user@sub.test.com",        # "@test.com"-оор төгсөхгүй
        "user@mytest.com",          # "@test.com"-тай төстэй боловч өөр домэйн
        "user@test.com.mn",         # "@test.com"-оор төгсөөгүй
        "user@TEST.COM",            # том жижиг үсгийг ялгадаг тул хориглогдоогүй
        "user@test.co",
        "test.com@example.com",
        "user@@example.com",        # давхар "@" нь одоогийн логикоор хүлээн зөвшөөрөгдөнө
    ],
)
def test_is_valid_email_accepts(email):
    assert validators.is_valid_email(email) is True


@pytest.mark.parametrize(
    "email",
    [
        "",                         # хоосон мөр
        "userexample.com",          # "@" байхгүй
        "plain text",
        " ",
        "user@test.com",            # хориглосон домэйн
        "@test.com",                # зөвхөн хориглосон дагавар
        "a@b@test.com",             # олон "@" боловч "@test.com"-оор төгссөн
    ],
)
def test_is_valid_email_rejects(email):
    assert validators.is_valid_email(email) is False


def test_is_valid_email_blocked_domain_is_case_sensitive():
    assert validators.is_valid_email("user@test.com") is False
    assert validators.is_valid_email("user@Test.com") is True


def test_is_valid_email_trailing_whitespace_bypasses_domain_check():
    # endswith нь зайг тооцдог тул "@test.com " хориглогдохгүй (одоогийн үйлдэл)
    assert validators.is_valid_email("user@test.com ") is True


@pytest.mark.parametrize("bad_input", [None, 123, 4.5, ["a@b.com"], b"a@b.com"])
def test_is_valid_email_non_string_raises_type_error(bad_input):
    with pytest.raises(TypeError):
        validators.is_valid_email(bad_input)


# ---------------------------------------------------------------------------
# password_strength
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "pw",
    [
        "",
        "a",
        "1234567",          # 7 тэмдэгт: зааг утгын доор
        "abc123",           # үсэг+цифр боловч богино
        "Ab1!xyz",          # 7 тэмдэгт, бүх төрөл агуулсан ч богино
        "       ",          # 7 зай
    ],
)
def test_password_strength_weak_when_shorter_than_8(pw):
    assert validators.password_strength(pw) == "weak"


@pytest.mark.parametrize(
    "pw",
    [
        "abcdefgh",         # яг 8: зөвхөн үсэг
        "12345678",         # яг 8: зөвхөн цифр
        "abcdefghijklmnop", # урт, зөвхөн үсэг
        "1234567890123",    # урт, зөвхөн цифр
        "!@#$%^&*",         # үсэг, цифргүй тэмдэгтүүд
        "        ",         # 8 зай
        "ABCD EFGH",        # зайтай ч цифргүй
    ],
)
def test_password_strength_medium_when_single_character_class(pw):
    assert validators.password_strength(pw) == "medium"


@pytest.mark.parametrize(
    "pw",
    [
        "abcdefg1",         # яг 8: үсэг + цифр
        "1abcdefg",
        "Password123",
        "pass word 1",
        "abc12345!@#",
        "пароль12",         # кирилл үсэг + цифр (str.isalpha Unicode дэмждэг)
    ],
)
def test_password_strength_strong_with_letters_and_digits(pw):
    assert validators.password_strength(pw) == "strong"


def test_password_strength_length_boundary():
    assert validators.password_strength("a1" * 3 + "b") == "weak"     # 7
    assert validators.password_strength("a1" * 3 + "bc") == "strong"  # 8


def test_password_strength_returns_only_known_labels():
    samples = ["", "short1", "abcdefgh", "abcdefg1", "!@#$%^&*()"]
    assert {validators.password_strength(s) for s in samples} <= {"weak", "medium", "strong"}


@pytest.mark.parametrize("bad_input", [None, 12345678, 3.14, ["password1"]])
def test_password_strength_non_string_raises_type_error(bad_input):
    with pytest.raises(TypeError):
        validators.password_strength(bad_input)
