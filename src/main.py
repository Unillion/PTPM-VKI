"""Точка входа: собирает модули и запускает сквозной сценарий."""

import logging

from controller import RegistrationController
from database import RegistrationDatabase
from external_service import EmailService
from logger import setup_logging
from registration_validator import RegistrationValidator
from user_interface import ConsoleUserInterface


def main() -> None:
    setup_logging()
    logging.info("Приложение запущено")

    controller = RegistrationController(
        ui=ConsoleUserInterface(),
        validator=RegistrationValidator(),
        db=RegistrationDatabase("registrations.db"),
        external=EmailService(),
    )

    result = controller.run()
    print("Результат:", result)


if __name__ == "__main__":
    main()
