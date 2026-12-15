from abc import ABC, abstractmethod


class UserInterface(ABC):
    """Интерфейс взаимодействия с пользователем."""

    @abstractmethod
    def get_input(self) -> tuple:
        """Возвращает (логин, пароль, подтверждение)."""


class ConsoleUserInterface(UserInterface):
    def get_input(self) -> tuple:
        login = input("Логин: ").strip()
        password = input("Пароль: ")
        confirm = input("Подтверждение пароля: ")
        return login, password, confirm
