import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from validators import ValidationError, validate_login, validate_password, validate_passwords_match
from main import register_user

GOOD_PASSWORD = "Привет1!"


class TestLogin(unittest.TestCase):

    def test_valid_login_passes(self):
        validate_login("john_doe")

    def test_short_login_raises_error(self):
        with self.assertRaises(ValidationError):
            validate_login("abcd")

    def test_empty_login_raises_error(self):
        with self.assertRaises(ValidationError):
            validate_login("")

    def test_login_with_newline_at_end_raises_error(self):
        with self.assertRaises(ValidationError):
            validate_login("john_doe\n")

    def test_email_with_double_dots_raises_error(self):
        with self.assertRaises(ValidationError):
            validate_login("us..er@example.com")

    def test_blacklisted_login_raises_error(self):
        with self.assertRaises(ValidationError):
            validate_login("admin")


class TestPassword(unittest.TestCase):

    def test_valid_password_passes(self):
        validate_password(GOOD_PASSWORD)

    def test_short_password_raises_error(self):
        with self.assertRaises(ValidationError):
            validate_password("Пар1!")

    def test_password_with_latin_letters_raises_error(self):
        with self.assertRaises(ValidationError):
            validate_password("Привет1!a")

    def test_password_without_digit_raises_error(self):
        with self.assertRaises(ValidationError):
            validate_password("Привет!!")


class TestRegistration(unittest.TestCase):

    def test_different_passwords_raise_error(self):
        with self.assertRaises(ValidationError):
            validate_passwords_match("Привет1!", "Привет2!")

    def test_register_user_returns_true_for_valid_data(self):
        ok, message = register_user("john_doe", GOOD_PASSWORD, GOOD_PASSWORD)
        self.assertTrue(ok)
        self.assertEqual(message, "")


if __name__ == "__main__":
    unittest.main()
