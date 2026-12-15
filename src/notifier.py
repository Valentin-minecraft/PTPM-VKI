from abc import ABC, abstractmethod


class Notifier(ABC):
    """Интерфейс сторонней зависимости (например, email-сервера)."""

    @abstractmethod
    def send(self, message: str) -> bool:
        """Отправляет строку-результат."""


class EmailNotifier(Notifier):
    def send(self, message: str) -> bool:
        # Имитация отправки на почтовый сервер
        print(f"[EMAIL] {message}")
        return True
