"""Класс-контроллер (Controller) — бизнес-логика сквозного сценария.

Сценарий:
1. Запросить у пользователя входные данные (через UserInterface).
2. Если для данных нет записи в БД — вычислить результат
   (через RegistrationValidator) и добавить запись в БД;
   если запись есть — взять результат из БД.
3. Отправить строку-результат сторонней зависимости (ExternalService).
4. Вернуть результат выполнения операции.
"""

import logging

from database import RegistrationDatabase
from external_service import ExternalService
from registration_validator import RegistrationValidator
from user_interface import UserInterface


class RegistrationController:
    """Связывает UI, валидатор, БД и сторонний сервис в один сценарий."""

    def __init__(self, ui: UserInterface, validator: RegistrationValidator,
                 db: RegistrationDatabase, external: ExternalService):
        self._ui = ui
        self._validator = validator
        self._db = db
        self._external = external

    def run(self) -> str:
        """Выполнить сквозной сценарий регистрации.

        :return: строка-результат операции.
        """
        login, password, confirm = self._ui.get_registration_data()
        logging.info("Получены данные от пользователя: login=%r", login)

        record = self._db.get_record(login, password, confirm)
        if record is not None:
            logging.info("Запись найдена в БД, результат взят из кэша")
            result = record["result"]
        else:
            ok, error = self._validator.validate(login, password, confirm)
            if ok:
                result = f"Регистрация пользователя {login!r} прошла успешно"
                self._db.add_record(login, password, confirm, result)
            else:
                result = f"Ошибка регистрации пользователя {login!r}: {error}"
                self._db.add_record(login, password, confirm, result, error)
            logging.info("Результат вычислен и сохранён в БД")

        self._external.send(result)
        return result
