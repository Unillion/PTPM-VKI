from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC


class CalculatorPage:
    """Page Object для приложения AngularJS Simple Calculator.

    Инкапсулирует локаторы элементов и логику взаимодействия:
    ввод операндов, выбор операции, кнопки +1/-1 и чтение результата.
    Тесты работают только через публичные методы этого класса.
    """

    URL = "https://www.globalsqa.com/angularJs-protractor/SimpleCalculator/"

    # Локаторы элементов (защищённые переменные-кортежи By)
    _INPUT_FIRST = (By.CSS_SELECTOR, "input[ng-model='a']")
    _INPUT_SECOND = (By.CSS_SELECTOR, "input[ng-model='b']")
    _SELECT_OPERATION = (By.CSS_SELECTOR, "select[ng-model='operation']")
    _BUTTON_INC_A = (By.CSS_SELECTOR, "button[ng-click='inca()']")
    _BUTTON_DEC_A = (By.CSS_SELECTOR, "button[ng-click='deca()']")
    _BUTTON_INC_B = (By.CSS_SELECTOR, "button[ng-click='incb()']")
    _BUTTON_DEC_B = (By.CSS_SELECTOR, "button[ng-click='decb()']")
    _RESULT = (By.CSS_SELECTOR, "b.result")

    def __init__(self, driver, timeout: int = 10, url: str = None):
        self._driver = driver
        self._wait = WebDriverWait(driver, timeout)
        if url:
            self.URL = url

    # --- Навигация -------------------------------------------------------

    def open(self) -> "CalculatorPage":
        """Открывает страницу калькулятора и ждёт отрисовки результата."""
        self._driver.get(self.URL)
        self._wait.until(EC.presence_of_element_located(self._RESULT))
        return self

    # --- Ввод данных -----------------------------------------------------

    def _type(self, locator, value) -> None:
        """Очищает поле и вводит значение."""
        element = self._wait.until(EC.element_to_be_clickable(locator))
        element.clear()
        element.send_keys(str(value))

    def enter_first_number(self, number) -> None:
        """Вводит первый операнд (a)."""
        self._type(self._INPUT_FIRST, number)

    def enter_second_number(self, number) -> None:
        """Вводит второй операнд (b)."""
        self._type(self._INPUT_SECOND, number)

    def select_operation(self, operation: str) -> None:
        """Выбирает арифметическую операцию в выпадающем списке."""
        select_element = self._wait.until(
            EC.element_to_be_clickable(self._SELECT_OPERATION)
        )
        Select(select_element).select_by_value(operation)

    def get_available_operations(self) -> list:
        """Возвращает список доступных операций (value всех option)."""
        select_element = self._wait.until(
            EC.presence_of_element_located(self._SELECT_OPERATION)
        )
        return [opt.get_attribute("value") for opt in Select(select_element).options]

    # --- Кнопки инкремента/декремента ------------------------------------

    def increment_first(self) -> None:
        """Нажимает кнопку '+1' для первого операнда."""
        self._wait.until(EC.element_to_be_clickable(self._BUTTON_INC_A)).click()

    def decrement_first(self) -> None:
        """Нажимает кнопку '-1' для первого операнда."""
        self._wait.until(EC.element_to_be_clickable(self._BUTTON_DEC_A)).click()

    def increment_second(self) -> None:
        """Нажимает кнопку '+1' для второго операнда."""
        self._wait.until(EC.element_to_be_clickable(self._BUTTON_INC_B)).click()

    def decrement_second(self) -> None:
        """Нажимает кнопку '-1' для второго операнда."""
        self._wait.until(EC.element_to_be_clickable(self._BUTTON_DEC_B)).click()

    # --- Чтение результата -----------------------------------------------

    def get_result_text(self) -> str:
        """Возвращает полный текст строки результата (например, '3 + 5 = 8')."""
        return self._driver.find_element(*self._RESULT).text.strip()

    def get_result_value(self) -> str:
        """Возвращает только значение результата — часть после знака '='."""
        return self.get_result_text().split("=")[-1].strip()

    def wait_for_result(self, expected: str, timeout: int = 10) -> bool:
        """Ждёт, пока результат примет ожидаемое значение (Angular пересчитывает
        его автоматически при изменении модели)."""
        wait = WebDriverWait(self._driver, timeout)
        return wait.until(
            EC.text_to_be_present_in_element(self._RESULT, f"= {expected}")
        )

    def calculate(self, first, operation: str, second, expected) -> str:
        """Составное действие: вводит операнды, выбирает операцию и ждёт
        появления ожидаемого результата. Возвращает фактический результат."""
        self.enter_first_number(first)
        self.select_operation(operation)
        self.enter_second_number(second)
        self.wait_for_result(str(expected))
        return self.get_result_value()
