"""Класс взаимодействия с пользователем.

Интерфейс задан абстрактным базовым классом UserInterface,
консольная реализация — ConsoleUserInterface (через input()).
"""

from abc import ABC, abstractmethod


class UserInterface(ABC):
    """Абстрактный интерфейс получения данных от пользователя."""

    @abstractmethod
    def get_registration_data(self) -> tuple[str, str, str]:
        """Запросить у пользователя логин, пароль и подтверждение пароля.

        :return: кортеж (login, password, confirm).
        """


class ConsoleUserInterface(UserInterface):
    """Консольная реализация интерфейса пользователя."""

    def get_registration_data(self) -> tuple[str, str, str]:
        login = input("Введите логин: ")
        password = input("Введите пароль: ")
        confirm = input("Подтвердите пароль: ")
        return login, password, confirm
