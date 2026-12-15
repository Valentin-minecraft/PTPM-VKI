import re

BLACKLIST = {
    "admin", "root", "administrator", "user", "test", "guest", "manager",
    "support", "moderator", "superuser", "qwerty", "system", "operator",
}

PHONE_RE = re.compile(r"\+[0-9]-[0-9]{3}-[0-9]{3}-[0-9]{4}\Z")
EMAIL_RE = re.compile(
    r"(?!\.)(?!.*\.\.)[A-Za-z0-9._%+\-]+(?<!\.)"
    r"@(?:[A-Za-z0-9](?:[A-Za-z0-9\-]*[A-Za-z0-9])?\.)+[A-Za-z]{2,}\Z"
)
PLAIN_LOGIN_RE = re.compile(r"[A-Za-z0-9_]{5,}\Z")
PASSWORD_RE = re.compile(r"[А-Яа-яЁё0-9!@#$%^&*()_\-+=<>?/\\|.,:;{}\[\]~`\"']+\Z")
SPECIAL_RE = re.compile(r"[!@#$%^&*()_\-+=<>?/\\|.,:;{}\[\]~`\"']")


class RegistrationChecker:
    """Класс вычислений: проверка данных регистрации (метод из ЛР1)."""

    def check(self, login: str, password: str, confirm: str) -> tuple:
        """Возвращает (True, "") или (False, "причина отказа")."""
        if not login:
            return False, "Логин не может быть пустым"

        if not PHONE_RE.match(login) and not EMAIL_RE.match(login):
            if len(login) < 5:
                return False, "Логин-строка должен содержать минимум 5 символов"
            if not PLAIN_LOGIN_RE.match(login):
                return False, "Логин-строка может содержать только латиницу, цифры и '_'"

        if login.lower() in BLACKLIST:
            return False, "Логин находится в чёрном списке"

        if not password:
            return False, "Пароль не может быть пустым"
        if len(password) < 7:
            return False, "Пароль должен содержать минимум 7 символов"
        if not PASSWORD_RE.match(password):
            return False, "Пароль может содержать только кириллицу, цифры и спецсимволы"
        if not re.search(r"[А-ЯЁ]", password):
            return False, "Пароль должен содержать заглавную букву"
        if not re.search(r"[а-яё]", password):
            return False, "Пароль должен содержать строчную букву"
        if not re.search(r"[0-9]", password):
            return False, "Пароль должен содержать цифру"
        if not SPECIAL_RE.search(password):
            return False, "Пароль должен содержать спецсимвол"

        if password != confirm:
            return False, "Пароль и подтверждение не совпадают"

        return True, ""
