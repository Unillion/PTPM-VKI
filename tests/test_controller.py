"""Интеграционные тесты контроллера и тест изоляции модулей.

Интеграционные тесты используют НАСТОЯЩИЕ валидатор и БД (SQLite в памяти),
а ввод пользователя и сторонний сервис подменяются заглушками —
ровно так, как требует задание при проверке изоляции модулей.
"""

import os
import sys
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from controller import RegistrationController
from database import RegistrationDatabase
from registration_validator import RegistrationValidator
from user_interface import ConsoleUserInterface


class TestControllerIntegration(unittest.TestCase):
    """Интеграционные тесты сквозного сценария (реальные валидатор + БД)."""

    def setUp(self):
        self.db = RegistrationDatabase(":memory:")
        self.validator = RegistrationValidator()
        self.external = Mock()          # заглушка стороннего сервиса
        self.external.send.return_value = True

    def tearDown(self):
        self.db.close()

    def _make_controller(self, inputs):
        ui = ConsoleUserInterface()
        controller = RegistrationController(ui, self.validator,
                                            self.db, self.external)
        values = iter(inputs)
        return controller, patch("builtins.input", lambda prompt: next(values))

    def test_successful_registration_full_flow(self):
        """Интеграционный: ввод -> валидация -> запись в БД -> отправка."""
        controller, input_patch = self._make_controller(
            ["user_01", "Пароль1!", "Пароль1!"]
        )
        with input_patch:
            result = controller.run()

        self.assertIn("успешно", result)
        # результат сохранён в БД
        record = self.db.get_record("user_01", "Пароль1!", "Пароль1!")
        self.assertIsNotNone(record)
        self.assertEqual(record["result"], result)
        self.assertIsNone(record["error"])
        # строка-результат отправлена сторонней зависимости
        self.external.send.assert_called_once_with(result)

    def test_second_run_takes_result_from_db_without_validation(self):
        """Интеграционный: повторный запрос берёт результат из БД,
        валидатор при этом НЕ вызывается."""
        args = ["user_02", "Пароль1!", "Пароль1!"]
        controller, input_patch = self._make_controller(args)
        with input_patch:
            first = controller.run()

        # оборачиваем валидатор шпионом и повторяем сценарий
        self.validator.validate = Mock(side_effect=AssertionError(
            "Валидатор не должен вызываться при наличии записи в БД"
        ))
        controller, input_patch = self._make_controller(args)
        with input_patch:
            second = controller.run()

        self.assertEqual(first, second)
        self.validator.validate.assert_not_called()
        self.assertEqual(self.external.send.call_count, 2)

    def test_invalid_data_stores_error_and_sends_it(self):
        """Интеграционный: ошибка валидации попадает в БД и в отправку."""
        controller, input_patch = self._make_controller(
            ["admin", "Пароль1!", "Пароль1!"]  # логин из чёрного списка
        )
        with input_patch:
            result = controller.run()

        self.assertIn("Ошибка регистрации", result)
        record = self.db.get_record("admin", "Пароль1!", "Пароль1!")
        self.assertIsNotNone(record)
        self.assertIsNotNone(record["error"])
        self.assertIn("чёрный список", record["error"])
        self.external.send.assert_called_once_with(result)


class TestControllerIsolation(unittest.TestCase):
    """Проверка изоляции модуля Controller: все зависимости — заглушки."""

    def test_controller_orchestrates_dependencies_with_mocks(self):
        """Controller вызывает зависимости в правильном порядке,
        даже когда все они подменены моками."""
        ui = Mock()
        ui.get_registration_data.return_value = ("user_03", "pass", "pass")
        validator = Mock()
        validator.validate.return_value = (True, "")
        db = Mock()
        db.get_record.return_value = None  # записи в БД нет
        external = Mock()

        controller = RegistrationController(ui, validator, db, external)
        result = controller.run()

        ui.get_registration_data.assert_called_once_with()
        db.get_record.assert_called_once_with("user_03", "pass", "pass")
        validator.validate.assert_called_once_with("user_03", "pass", "pass")
        db.add_record.assert_called_once()
        external.send.assert_called_once_with(result)
        self.assertIn("успешно", result)


if __name__ == "__main__":
    unittest.main(verbosity=2)
