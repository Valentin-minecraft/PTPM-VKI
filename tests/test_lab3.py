import contextlib
import io
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import main as app_main
from checker import RegistrationChecker
from controller import Controller
from database import Database
from notifier import EmailNotifier, Notifier
from user_interface import ConsoleUserInterface, UserInterface

GOOD = ("john_doe", "Привет1!", "Привет1!")


def make_controller(user_data, checker=None):
    """Контроллер с настоящей БД в памяти и заглушками для ввода и отправки."""
    ui = mock.Mock(spec=UserInterface)
    ui.get_input.return_value = user_data
    notifier = mock.Mock(spec=Notifier)
    db = Database(":memory:")
    controller = Controller(checker or RegistrationChecker(), db, ui, notifier)
    return controller, db, notifier


class TestController(unittest.TestCase):

    def test_new_valid_user_is_checked_saved_and_sent(self):
        # интеграция: Controller + RegistrationChecker + Database
        controller, db, notifier = make_controller(GOOD)

        result = controller.run()

        self.assertEqual(result, (True, ""))
        self.assertEqual(db.get_record(*GOOD), (True, ""))
        notifier.send.assert_called_once_with("Регистрация john_doe: успешно")

    def test_invalid_user_error_is_saved_and_sent(self):
        # интеграция: ошибка проверки попадает в БД и в отправляемое сообщение
        data = ("admin", "Привет1!", "Привет1!")
        controller, db, notifier = make_controller(data)

        ok, error = controller.run()

        self.assertFalse(ok)
        self.assertEqual(db.get_record(*data), (False, error))
        self.assertIn(error, notifier.send.call_args[0][0])

    def test_second_run_takes_result_from_db_not_from_checker(self):
        # интеграция: при повторном вводе проверка не вызывается
        checker = mock.Mock(wraps=RegistrationChecker())
        controller, db, notifier = make_controller(GOOD, checker)

        first = controller.run()
        second = controller.run()

        self.assertEqual(first, second)
        checker.check.assert_called_once_with(*GOOD)
        self.assertEqual(notifier.send.call_count, 2)

    def test_existing_db_record_is_used_with_fake_checker(self):
        # изоляция: проверяющий класс подменён, результат берётся из БД
        checker = mock.Mock()
        controller, db, notifier = make_controller(GOOD, checker)
        db.add_record(*GOOD, False, "ошибка из базы")

        result = controller.run()

        self.assertEqual(result, (False, "ошибка из базы"))
        checker.check.assert_not_called()

    def test_all_validation_rules_through_controller(self):
        cases = [
            (("", "Привет1!", "Привет1!"), False),
            (("abcd", "Привет1!", "Привет1!"), False),
            (("john-doe", "Привет1!", "Привет1!"), False),
            (("ROOT_", "Привет1!", "Привет1!"), True),
            (("+7-999-123-4567", "Привет1!", "Привет1!"), True),
            (("user@example.com", "Привет1!", "Привет1!"), True),
            (("system", "Привет1!", "Привет1!"), False),
            ((GOOD[0], "", ""), False),
            ((GOOD[0], "Пр1!", "Пр1!"), False),
            ((GOOD[0], "Привет1!a", "Привет1!a"), False),
            ((GOOD[0], "привет1!", "привет1!"), False),
            ((GOOD[0], "ПРИВЕТ1!", "ПРИВЕТ1!"), False),
            ((GOOD[0], "Привет!!", "Привет!!"), False),
            ((GOOD[0], "Привет12", "Привет12"), False),
            ((GOOD[0], "Привет1!", "Привет2!"), False),
        ]
        for data, expected in cases:
            with self.subTest(data=data):
                controller, db, notifier = make_controller(data)
                ok, error = controller.run()
                self.assertEqual(ok, expected)
                self.assertEqual(error == "", expected)
                notifier.send.assert_called_once()


class TestDatabase(unittest.TestCase):

    def test_add_get_and_delete_record(self):
        db = Database(":memory:")
        self.assertIsNone(db.get_record("a", "b", "c"))

        db.add_record("a", "b", "c", True)
        self.assertEqual(db.get_record("a", "b", "c"), (True, ""))

        db.delete_record("a", "b", "c")
        self.assertIsNone(db.get_record("a", "b", "c"))
        db.close()


class TestConsoleAndEmail(unittest.TestCase):

    def test_console_ui_reads_three_lines_from_input(self):
        with mock.patch("builtins.input", side_effect=["  john_doe ", "Привет1!", "Привет1!"]):
            self.assertEqual(ConsoleUserInterface().get_input(), GOOD)

    def test_email_notifier_only_imitates_sending(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertTrue(EmailNotifier().send("привет"))
        self.assertIn("привет", out.getvalue())


class TestMain(unittest.TestCase):

    def test_main_full_scenario_with_stubs(self):
        # интеграция: main собирает все классы, ввод и отправка подменены
        out = io.StringIO()
        with mock.patch("builtins.input", side_effect=list(GOOD)), \
                mock.patch.object(app_main, "Database", return_value=Database(":memory:")), \
                mock.patch.object(app_main, "EmailNotifier") as fake_email, \
                contextlib.redirect_stdout(out):
            app_main.main()

        fake_email.return_value.send.assert_called_once_with("Регистрация john_doe: успешно")
        self.assertEqual(out.getvalue().splitlines(), ["True", ""])


if __name__ == "__main__":
    unittest.main()
