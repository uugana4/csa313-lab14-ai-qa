"""test_validators.py — validators.py-ийн pytest тестүүд (СПЕЦИФИКАЦИЙН дагуу).

Анхаар: validators.py-ийн одоогийн хэрэгжүүлэлт is_valid_email-д спецификациас
зөрсөн тул доорх тестүүдийн зарим нь ТОДОРХОЙ БАЙДЛААР УНАНА. Энэ нь тестийн
алдаа биш, кодын алдааг илрүүлж буй гол үр дүн юм:
  - '@' яг нэг байх (дүрэм 1)         -> код '@' олон байхыг зөвшөөрдөг
  - '@'-ийн дараа '.' байх (дүрэм 2)  -> код домэйны цэгийг шалгадаггүй
  - '@'-ийн өмнөх хэсэг хоосон биш (3) -> код хоосон local хэсгийг зөвшөөрдөг
password_strength нь спецификацтай таарч байгаа тул бүх тест нь амжилттай.
"""
import pytest

import validators


# ---------------------------------------------------------------------------
# is_valid_email
# ---------------------------------------------------------------------------

class TestIsValidEmailValid:
    @pytest.mark.parametrize(
        "email",
        [
            "a@b.co",                # хамгийн энгийн зөв хэлбэр
            "user@example.com",
            "first.last@mail.example.org",
            "a@b.c",                 # домэйн хэсэг хамгийн богино, цэгтэй
            "user+tag@sub.domain.mn",
            "a@mytest.com",          # test.com биш, зөвхөн төстэй домэйн
            "a@test.com.mn",         # test.com домэйн биш
            "a@test.org",
        ],
    )
    def test_valid_emails_accepted(self, email):
        assert validators.is_valid_email(email) is True


class TestIsValidEmailRule1ExactlyOneAt:
    """Дүрэм 1: '@' тэмдэгт яг НЭГ байх ёстой."""

    @pytest.mark.parametrize(
        "email",
        [
            "ab.co",              # '@' огт байхгүй
            "plainaddress",
            "",                   # хоосон мөр
            "a@@b.co",            # хоёр '@' дараалсан
            "a@b@c.co",           # хоёр '@' тусдаа
            "a@b.co@c.co",        # домэйны дараа дахин '@'
            "@@b.co",
        ],
    )
    def test_wrong_number_of_at_rejected(self, email):
        assert validators.is_valid_email(email) is False


class TestIsValidEmailRule2DotInDomain:
    """Дүрэм 2: '@'-ийн ДАРААХ хэсэгт дор хаяж нэг '.' байх ёстой."""

    @pytest.mark.parametrize(
        "email",
        [
            "a@b",                # домэйнд цэг байхгүй
            "user@localhost",
            "a.b@c",              # цэг нь '@'-ийн ӨМНӨ талд байгаа — тооцохгүй
            "first.last@domain",
            "a@",                 # '@'-ийн дараа юу ч байхгүй
        ],
    )
    def test_domain_without_dot_rejected(self, email):
        assert validators.is_valid_email(email) is False


class TestIsValidEmailRule3NonEmptyLocal:
    """Дүрэм 3: '@'-ийн өмнөх хэсэг хоосон биш байх ёстой."""

    @pytest.mark.parametrize(
        "email",
        [
            "@b.co",
            "@example.com",
            "@x.y",
        ],
    )
    def test_empty_local_part_rejected(self, email):
        assert validators.is_valid_email(email) is False


class TestIsValidEmailRule4TestDomain:
    """Дүрэм 4: test.com домэйныг хүлээж авахгүй."""

    @pytest.mark.parametrize(
        "email",
        [
            "a@test.com",
            "user@test.com",
            "first.last@test.com",
        ],
    )
    def test_test_com_domain_rejected(self, email):
        assert validators.is_valid_email(email) is False

    def test_similar_domain_is_not_blocked(self):
        # Зөвхөн яг test.com хориотой; "mytest.com" зөв домэйн хэвээр.
        assert validators.is_valid_email("a@mytest.com") is True


class TestIsValidEmailCombinedAndErrors:
    @pytest.mark.parametrize(
        "email",
        [
            "@test.com",          # хоосон local + test.com
            "a@@test.com",        # олон '@' + test.com
            "@",                  # зөвхөн '@'
            "@.",                 # хоосон local, домэйн нь зөвхөн цэг талаас
        ],
    )
    def test_multiple_violations_rejected(self, email):
        assert validators.is_valid_email(email) is False

    def test_return_type_is_bool(self):
        assert isinstance(validators.is_valid_email("a@b.co"), bool)
        assert isinstance(validators.is_valid_email("bad"), bool)

    @pytest.mark.parametrize("bad_input", [None, 123, 4.5, [], {}])
    def test_non_string_input_is_not_accepted(self, bad_input):
        # Спецификацид тодорхойлогдоогүй тул: False буцаах эсвэл TypeError
        # хаях хоёулаа зөвшөөрөгдөнө, гэхдээ True БОЛОХ ЁСГҮЙ.
        try:
            result = validators.is_valid_email(bad_input)
        except TypeError:
            return
        assert result is False


# ---------------------------------------------------------------------------
# password_strength
# ---------------------------------------------------------------------------

class TestPasswordWeak:
    @pytest.mark.parametrize(
        "pw",
        [
            "",              # хоосон
            "a",
            "1",
            "abc",
            "abc1234",       # урт 7 — зааг (өмнөх утга), тоо+үсэг байсан ч weak
            "Abcde1!",       # урт 7, бүх төрөл байсан ч weak
            "1234567",       # урт 7, зөвхөн тоо
            "abcdefg",       # урт 7, зөвхөн үсэг
        ],
    )
    def test_shorter_than_8_is_weak(self, pw):
        assert validators.password_strength(pw) == "weak"


class TestPasswordMedium:
    @pytest.mark.parametrize(
        "pw",
        [
            "abcdefgh",      # урт 8 (зааг), зөвхөн үсэг -> тоо дутуу
            "ABCDEFGH",      # зөвхөн том үсэг
            "12345678",      # урт 8 (зааг), зөвхөн тоо -> үсэг дутуу
            "1234567890123", # урт, зөвхөн тоо
            "abcdefghijklmnop",  # урт, зөвхөн үсэг
            "!!!!!!!!",      # тоо ч үсэг ч үгүй -> strong биш
            "@#$%^&*()",     # тусгай тэмдэгт л байна
            "        ",      # 8 хоосон зай
        ],
    )
    def test_long_but_missing_digit_or_letter_is_medium(self, pw):
        assert validators.password_strength(pw) == "medium"


class TestPasswordStrong:
    @pytest.mark.parametrize(
        "pw",
        [
            "abcd1234",      # урт 8 (зааг), үсэг + тоо
            "Abcdefg1",      # 8 тэмдэгт, 1 тоо л байна
            "1bcdefgh",      # тоо эхэнд, үсэг үлдсэн хэсэгт
            "abcdefg1",      # тоо төгсгөлд
            "P@ssw0rd!",
            "correcthorse9battery",
            "abcd123!",      # тусгай тэмдэгттэй ч strong
            "тест1234",      # кирилл үсэг + тоо (isalpha үнэн)
        ],
    )
    def test_long_with_digit_and_letter_is_strong(self, pw):
        assert validators.password_strength(pw) == "strong"


class TestPasswordBoundariesAndErrors:
    def test_length_boundary_7_vs_8(self):
        assert validators.password_strength("abc1234") == "weak"     # 7
        assert validators.password_strength("abc12345") == "strong"  # 8

    def test_length_boundary_with_single_class(self):
        assert validators.password_strength("abcdefg") == "weak"     # 7
        assert validators.password_strength("abcdefgh") == "medium"  # 8

    @pytest.mark.parametrize(
        "pw", ["", "abc1234", "abcdefgh", "abcd1234"]
    )
    def test_result_is_one_of_three_levels(self, pw):
        assert validators.password_strength(pw) in {"weak", "medium", "strong"}

    @pytest.mark.parametrize("bad_input", [None, 12345678, 3.14, [], {}])
    def test_non_string_input_is_never_strong(self, bad_input):
        # Спецификаци зөвхөн тэмдэгт мөр нууц үгийг тодорхойлдог. Мөр биш оролтод
        # TypeError шаардах нь спецификацид байхгүй (AI зохиосон) тул шаардлагыг
        # сулруулсан: TypeError хаяж болно, гэхдээ "strong" буцаах ёсгүй.
        try:
            result = validators.password_strength(bad_input)
        except TypeError:
            return
        assert result != "strong"
