import os
import sys
import unittest

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src import CalculatorPage


def create_driver() -> webdriver.Chrome:
    """Создаёт headless Chrome. Selenium Manager (Selenium 4.6+) сам
    подбирает подходящий ChromeDriver."""
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1280,800")
    chrome_binary = os.environ.get("CHROME_BINARY")
    if chrome_binary:
        options.binary_location = chrome_binary
    chromedriver = os.environ.get("CHROMEDRIVER_PATH")
    service = Service(chromedriver) if chromedriver else Service()
    return webdriver.Chrome(service=service, options=options)


class TestCalculator(unittest.TestCase):
    """UI-тесты AngularJS Simple Calculator через Page Object Model.

    Каждый тест независим: браузер поднимается в setUp() и
    закрывается в tearDown().
    """

    def setUp(self):
        self.driver = create_driver()
        # URL можно переопределить переменной окружения (например, для
        # локальной копии страницы при недоступности CDN в CI).
        url = os.environ.get("CALC_URL")
        self.page = CalculatorPage(self.driver, url=url).open()

    def tearDown(self):
        self.driver.quit()

    # --- Арифметические операции -----------------------------------------

    def test_addition(self):
        result = self.page.calculate(3, "+", 5, 8)
        self.assertEqual(result, "8")

    def test_subtraction(self):
        result = self.page.calculate(10, "-", 4, 6)
        self.assertEqual(result, "6")

    def test_multiplication(self):
        result = self.page.calculate(7, "*", 6, 42)
        self.assertEqual(result, "42")

    def test_division(self):
        result = self.page.calculate(15, "/", 3, 5)
        self.assertEqual(result, "5")

    def test_all_operations_in_one_run(self):
        """Последовательная смена операции пересчитывает результат."""
        cases = [
            (12, "+", 8, "20"),
            (12, "-", 8, "4"),
            (12, "*", 8, "96"),
            (12, "/", 8, "1.5"),
        ]
        for first, op, second, expected in cases:
            with self.subTest(operation=op):
                result = self.page.calculate(first, op, second, expected)
                self.assertEqual(result, expected)

    def test_power_operation_is_not_available(self):
        """Операция '**' (возведение в степень) в интерфейсе отсутствует:
        приложение предоставляет только +, -, *, /."""
        self.assertEqual(self.page.get_available_operations(), ["+", "-", "*", "/"])

    # --- Деление на ноль и граничные значения ----------------------------

    def test_division_by_zero(self):
        """При делении на ноль JS-логика возвращает Infinity, который
        Angular 1.0.7 отображает в интерполяции как 'null' — приложение
        не падает и не показывает сообщение об ошибке."""
        result = self.page.calculate(5, "/", 0, "null")
        self.assertEqual(result, "null")

    def test_zero_divided_by_number(self):
        result = self.page.calculate(0, "/", 7, 0)
        self.assertEqual(result, "0")

    def test_operands_are_zero(self):
        result = self.page.calculate(0, "+", 0, 0)
        self.assertEqual(result, "0")

    def test_negative_operands(self):
        result = self.page.calculate(-4, "*", -3, 12)
        self.assertEqual(result, "12")

    def test_negative_plus_positive(self):
        result = self.page.calculate(-10, "+", 4, -6)
        self.assertEqual(result, "-6")

    def test_decimal_operands(self):
        result = self.page.calculate(2.5, "+", 1.5, 4)
        self.assertEqual(result, "4")

    def test_large_numbers(self):
        result = self.page.calculate(999999999, "+", 1, 1000000000)
        self.assertEqual(result, "1000000000")

    # --- Кнопки +1 / -1 ----------------------------------------------------

    def test_increment_buttons(self):
        self.page.enter_first_number(0)
        self.page.enter_second_number(0)
        self.page.increment_first()
        self.page.increment_first()
        self.page.increment_second()
        self.page.wait_for_result("3")
        self.assertEqual(self.page.get_result_value(), "3")

    def test_decrement_buttons(self):
        # a: 5 -> 4, b: 2 -> 1, операция по умолчанию '+', итог 4 + 1 = 5
        self.page.enter_first_number(5)
        self.page.enter_second_number(2)
        self.page.decrement_first()
        self.page.decrement_second()
        self.page.wait_for_result("5")
        self.assertEqual(self.page.get_result_value(), "5")

    # --- Реактивность интерфейса ------------------------------------------

    def test_result_recalculates_on_operand_change(self):
        """Изменение операнда без смены операции пересчитывает результат."""
        self.page.calculate(2, "+", 2, 4)
        self.page.enter_first_number(10)
        self.page.wait_for_result("12")
        self.assertEqual(self.page.get_result_value(), "12")

    def test_result_recalculates_on_operation_change(self):
        self.page.calculate(6, "+", 3, 9)
        self.page.select_operation("*")
        self.page.wait_for_result("18")
        self.assertEqual(self.page.get_result_value(), "18")


if __name__ == "__main__":
    unittest.main()
