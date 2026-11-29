from validator import validate_registration


class RegistrationValidator:
    """Класс вычислений / валидации (логика из Лабораторной работы №1).

    Единственный публичный метод проверяет данные регистрации и
    возвращает кортеж (успех, сообщение_об_ошибке).
    """

    def validate(self, login: str, password: str, confirm: str) -> tuple[bool, str]:
        """Проверить логин, пароль и подтверждение пароля.

        :return: (True, "") при успехе, иначе (False, текст ошибки).
        """
        return validate_registration(login, password, confirm)
