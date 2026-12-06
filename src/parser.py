"""Модуль веб-парсера: извлечение сообщений форума с HTML-страниц."""

import requests
from bs4 import BeautifulSoup


class ForumParser:
    """Парсер сообщений форума/веб-страниц на базе requests + BeautifulSoup.

    Извлекает из HTML:
    - ID сообщения (из атрибута data-comment-id или id вида 'comment-<id>');
    - логин автора;
    - текст сообщения (с сохранением внутренней HTML-разметки).
    """

    DEFAULT_HEADERS = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        ),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "ru-RU,ru;q=0.9,en;q=0.8",
    }

    def __init__(self, timeout: int = 30):
        self._timeout = timeout
        self._session = requests.Session()
        self._session.headers.update(self.DEFAULT_HEADERS)

    # ---------- загрузка ----------

    def _fetch_html(self, url: str) -> str:
        """Скачивает HTML-код страницы с заголовками (User-Agent и др.)."""
        response = self._session.get(url, timeout=self._timeout)
        response.raise_for_status()
        return response.text

    # ---------- разбор ----------

    def _extract_comment_id(self, comment) -> int | None:
        """Извлекает ID сообщения из атрибутов элемента."""
        # Приоритет: data-comment-id
        data_id = comment.get("data-comment-id")
        if data_id and data_id.isdigit():
            return int(data_id)
        # Затем: id вида 'comment-123'
        elem_id = comment.get("id", "")
        if elem_id.startswith("comment-"):
            tail = elem_id.split("comment-")[-1]
            if tail.isdigit():
                return int(tail)
        return None

    def _extract_name(self, comment) -> str | None:
        """Извлекает логин автора сообщения."""
        author = comment.find(class_="author") or comment.find(class_="username")
        if author and author.get_text(strip=True):
            return author.get_text(strip=True)
        return None

    def _extract_message(self, comment) -> str | None:
        """Извлекает текст сообщения с сохранением внутренней HTML-разметки."""
        content = comment.find(class_="message-content") or comment.find(class_="content")
        if content:
            return content.decode_contents().strip()
        return None

    def parse_html(self, html: str) -> list:
        """Разбирает переданный HTML и возвращает список словарей сообщений."""
        soup = BeautifulSoup(html, "lxml")
        comments = soup.find_all(class_="comment") or soup.find_all("article")
        parsed = []
        for comment in comments:
            comment_id = self._extract_comment_id(comment)
            name = self._extract_name(comment)
            message = self._extract_message(comment)
            if comment_id is None or name is None or message is None:
                continue  # пропускаем неполные записи
            parsed.append({"id": comment_id, "name": name, "message": message})
        return parsed

    def parse_page(self, url: str) -> list:
        """Скачивает страницу по URL и извлекает сообщения форума.

        Возвращает список словарей вида {'id', 'name', 'message'}.
        """
        html = self._fetch_html(url)
        return self.parse_html(html)

    # ---------- сохранение ----------

    def save_to_db(self, parsed_data: list, repository) -> int:
        """Сохраняет собранные сообщения в БД через DatabaseRepository.

        Возвращает количество успешно добавленных записей.
        """
        saved = 0
        for item in parsed_data:
            try:
                repository.add(item["id"], item["name"], item["message"])
                saved += 1
            except ValueError:
                # дубль ID или нарушение валидации — пропускаем запись
                continue
        return saved

    def close(self) -> None:
        """Закрывает HTTP-сессию."""
        self._session.close()
