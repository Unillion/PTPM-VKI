"""Модульный тест консольного интерфейса с заглушкой input()."""

import os
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from user_interface import ConsoleUserInterface


class TestConsoleUserInterface(unittest.TestCase):

    def test_get_registration_data_reads_three_values(self):
        """input() подменяется заглушкой: метод возвращает введённые данные."""
        ui = ConsoleUserInterface()
        inputs = iter(["user_01", "Пароль1!", "Пароль1!"])

        with patch("builtins.input", lambda prompt: next(inputs)):
            login, password, confirm = ui.get_registration_data()

        self.assertEqual((login, password, confirm),
                         ("user_01", "Пароль1!", "Пароль1!"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
