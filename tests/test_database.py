import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from database import DatabaseRepository, DuplicateIdError


class TestDatabase(unittest.TestCase):

    def setUp(self):
        self.repo = DatabaseRepository(":memory:")

    def tearDown(self):
        self.repo.close()

    # add
    def test_add_new_comment_returns_true(self):
        self.assertTrue(self.repo.add(1, "Ivan", "Привет"))
        self.assertEqual(self.repo.get_by_id(1), {"id": 1, "name": "Ivan", "message": "Привет"})

    def test_add_duplicate_id_raises_error(self):
        self.repo.add(1, "Ivan", "Привет")
        with self.assertRaises(DuplicateIdError):
            self.repo.add(1, "Olga", "Другое")

    def test_add_with_wrong_id_type_raises_error(self):
        for bad_id in ("1", 1.5, None, True):
            with self.subTest(bad_id=bad_id):
                with self.assertRaises(ValueError):
                    self.repo.add(bad_id, "Ivan", "Привет")

    def test_add_with_too_long_name_raises_error(self):
        with self.assertRaises(ValueError):
            self.repo.add(1, "a" * 257, "Привет")

    def test_add_with_max_length_strings_is_ok(self):
        self.assertTrue(self.repo.add(1, "a" * 256, "б" * 8096))

    def test_add_with_too_long_message_raises_error(self):
        with self.assertRaises(ValueError):
            self.repo.add(1, "Ivan", "б" * 8097)

    def test_add_with_empty_or_wrong_type_name_and_message_raises_error(self):
        for name, message in [("", "текст"), (None, "текст"), ("Ivan", ""), ("Ivan", 5)]:
            with self.subTest(name=name, message=message):
                with self.assertRaises(ValueError):
                    self.repo.add(1, name, message)

    # get_by_id
    def test_get_by_id_returns_existing_comment(self):
        self.repo.add(5, "Olga", "Текст")
        self.assertEqual(self.repo.get_by_id(5)["name"], "Olga")

    def test_get_by_id_returns_none_for_missing_id(self):
        self.assertIsNone(self.repo.get_by_id(999))

    # get_by_name
    def test_get_by_name_returns_all_comments_of_user(self):
        self.repo.add(1, "Ivan", "Первое")
        self.repo.add(2, "Olga", "Чужое")
        self.repo.add(3, "Ivan", "Второе")
        result = self.repo.get_by_name("Ivan")
        self.assertEqual([c["id"] for c in result], [1, 3])

    def test_get_by_name_returns_empty_list_for_unknown_user(self):
        self.assertEqual(self.repo.get_by_name("Nobody"), [])

    # update
    def test_update_changes_message_of_existing_comment(self):
        self.repo.add(1, "Ivan", "Старый")
        self.assertTrue(self.repo.update(1, "Новый"))
        self.assertEqual(self.repo.get_by_id(1)["message"], "Новый")

    def test_update_missing_id_returns_false(self):
        self.assertFalse(self.repo.update(999, "Новый"))

    def test_update_with_too_long_message_raises_error(self):
        self.repo.add(1, "Ivan", "Старый")
        with self.assertRaises(ValueError):
            self.repo.update(1, "б" * 8097)
        self.assertEqual(self.repo.get_by_id(1)["message"], "Старый")

    # delete
    def test_delete_removes_existing_comment(self):
        self.repo.add(1, "Ivan", "Привет")
        self.assertTrue(self.repo.delete(1))
        self.assertIsNone(self.repo.get_by_id(1))

    def test_delete_missing_id_returns_false(self):
        self.assertFalse(self.repo.delete(999))


if __name__ == "__main__":
    unittest.main()
