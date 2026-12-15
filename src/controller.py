class Controller:
    """Сквозной сценарий: ввод -> БД или проверка -> отправка результата."""

    def __init__(self, checker, db, ui, notifier):
        self.checker = checker
        self.db = db
        self.ui = ui
        self.notifier = notifier

    def run(self) -> tuple:
        login, password, confirm = self.ui.get_input()

        record = self.db.get_record(login, password, confirm)
        if record is None:
            ok, error = self.checker.check(login, password, confirm)
            self.db.add_record(login, password, confirm, ok, error)
        else:
            ok, error = record

        if ok:
            text = f"Регистрация {login}: успешно"
        else:
            text = f"Регистрация {login}: отказ ({error})"
        self.notifier.send(text)

        return ok, error
