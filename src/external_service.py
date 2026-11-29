"""Класс сторонней зависимости.

Интерфейс задан абстрактным базовым классом ExternalService.
EmailService лишь имитирует передачу данных внешнему процессу
(email-серверу): никакой реальной сетевой активности не выполняется.
"""

import logging
from abc import ABC, abstractmethod


class ExternalService(ABC):
    """Абстрактный интерфейс стороннего сервиса."""

    @abstractmethod
    def send(self, message: str) -> bool:
        """Передать строку-результат стороннему процессу.

        :return: True, если передача (имитация) прошла успешно.
        """


class EmailService(ExternalService):
    """Имитация отправки результата на email-сервер."""

    def __init__(self, server_address: str = "smtp.example.com"):
        self.server_address = server_address

    def send(self, message: str) -> bool:
        logging.info(
            "Имитация отправки на %s: %s", self.server_address, message
        )
        return True
