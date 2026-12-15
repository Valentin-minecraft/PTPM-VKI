import sys
import unittest
from pathlib import Path
from unittest import mock

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from database import DatabaseRepository
from parser import ForumParser, HEADERS

FIXTURE = Path(__file__).parent / "fixtures" / "forum_page.html"


def load_fixture():
    return FIXTURE.read_text(encoding="utf-8")


class TestParser(unittest.TestCase):

    def setUp(self):
        self.parser = ForumParser()

    def test_parse_html_extracts_id_name_and_message(self):
        posts = self.parser.parse_html(load_fixture())
        self.assertEqual(posts[0], {"id": 101, "name": "Ivan", "message": "Привет, <b>мир</b>!"})
        self.assertEqual([p["id"] for p in posts], [101, 102, 103])

    def test_parse_html_skips_posts_without_id_or_author(self):
        posts = self.parser.parse_html(load_fixture())
        self.assertNotIn("Реклама", [p["name"] for p in posts])
        self.assertEqual(len(posts), 3)

    def test_parse_html_keeps_inner_html_markup(self):
        posts = self.parser.parse_html(load_fixture())
        self.assertIn("<br/>", posts[2]["message"])

    def test_parse_page_downloads_with_user_agent_header(self):
        # заглушка вместо настоящего запроса в интернет
        fake_response = mock.Mock(text=load_fixture())
        with mock.patch("parser.requests.get", return_value=fake_response) as fake_get:
            posts = self.parser.parse_page("https://forum.test/topic")

        fake_get.assert_called_once()
        self.assertEqual(fake_get.call_args[0][0], "https://forum.test/topic")
        self.assertIn("User-Agent", fake_get.call_args[1]["headers"])
        self.assertEqual(fake_get.call_args[1]["headers"], HEADERS)
        self.assertEqual(len(posts), 3)

    def test_parse_page_raises_error_on_http_error(self):
        fake_response = mock.Mock()
        fake_response.raise_for_status.side_effect = requests.HTTPError("404")
        with mock.patch("parser.requests.get", return_value=fake_response):
            with self.assertRaises(requests.HTTPError):
                self.parser.parse_page("https://forum.test/missing")

    def test_save_to_db_stores_all_parsed_posts(self):
        repo = DatabaseRepository(":memory:")
        saved = self.parser.save_to_db(self.parser.parse_html(load_fixture()), repo)
        self.assertEqual(saved, 3)
        self.assertEqual(len(repo.get_by_name("Ivan")), 2)
        repo.close()

    def test_save_to_db_skips_already_saved_posts(self):
        repo = DatabaseRepository(":memory:")
        posts = self.parser.parse_html(load_fixture())
        self.parser.save_to_db(posts, repo)
        self.assertEqual(self.parser.save_to_db(posts, repo), 0)
        repo.close()


if __name__ == "__main__":
    unittest.main()
