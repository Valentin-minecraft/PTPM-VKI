import re

import requests
from bs4 import BeautifulSoup

from database import DuplicateIdError

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/120.0 Safari/537.36",
    "Accept-Language": "ru-RU,ru;q=0.9",
}


class ForumParser:
    """Парсер страницы форума. Разметка поста:
    <div class="post" id="post-101">
        <a class="username">Логин</a>
        <div class="post-content">Текст <b>с разметкой</b></div>
    </div>
    """

    def __init__(self, timeout: int = 10):
        self.timeout = timeout

    def download(self, url: str) -> str:
        response = requests.get(url, headers=HEADERS, timeout=self.timeout)
        response.raise_for_status()
        return response.text

    def parse_html(self, html: str) -> list:
        soup = BeautifulSoup(html, "lxml")
        result = []
        for post in soup.select("div.post"):
            match = re.search(r"\d+", post.get("id", ""))
            author = post.select_one(".username")
            content = post.select_one(".post-content")
            if not (match and author and content):
                continue  # пост без id, автора или текста пропускаем
            result.append({
                "id": int(match.group()),
                "name": author.get_text(strip=True),
                "message": content.decode_contents().strip(),
            })
        return result

    def parse_page(self, url: str) -> list:
        return self.parse_html(self.download(url))

    def save_to_db(self, parsed_data: list, repository) -> int:
        """Сохраняет сообщения в БД, уже существующие пропускает. Возвращает число новых."""
        saved = 0
        for item in parsed_data:
            try:
                repository.add(item["id"], item["name"], item["message"])
                saved += 1
            except DuplicateIdError:
                pass
        return saved
