from checker import RegistrationChecker
from controller import Controller
from database import Database
from notifier import EmailNotifier
from user_interface import ConsoleUserInterface


def main():
    controller = Controller(RegistrationChecker(), Database("users.db"),
                            ConsoleUserInterface(), EmailNotifier())
    ok, error = controller.run()
    print(ok)
    print(error)


if __name__ == "__main__":  # pragma: no cover
    main()
