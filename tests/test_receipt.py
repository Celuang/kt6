import pytest
import allure
from src.receipt_generator import ReceiptGenerator, ServiceItem


@allure.feature("Кассовый модуль")
class TestReceiptCalculation:
    """Тесты расчёта стоимости"""
    
    @allure.story("Расчёт стоимости")
    @allure.severity(allure.severity_level.CRITICAL)
    @allure.title("Корректный расчёт итогов со скидкой и налогом")
    def test_correct_calculation_with_discount(self):
        """Тест корректного расчёта скидки и НДС"""
        with allure.step("Создание чека и добавление услуг"):
            receipt = ReceiptGenerator()
            receipt.add_service("Бассейн", 2, 500)
            receipt.add_service("Шкафчик", 1, 150)
            receipt.set_discount(10)
        
        with allure.step("Расчёт итогов"):
            totals = receipt.calculate_totals()
        
        with allure.step("Проверка расчётов"):
            assert totals["subtotal"] == 1150
            assert totals["discount_amount"] == 115
            assert totals["total_without_vat"] == 1035
            assert totals["vat_amount"] == 207
            assert totals["final_total"] == 1242
    
    @allure.story("Расчёт стоимости")
    @allure.severity(allure.severity_level.CRITICAL)
    @allure.title("Расчёт без скидки")
    def test_calculation_without_discount(self):
        """Тест расчёта без скидки"""
        receipt = ReceiptGenerator()
        receipt.add_service("Тренажёрный зал", 1, 300)
        receipt.add_service("Групповые занятия", 2, 400)
        
        totals = receipt.calculate_totals()
        
        assert totals["subtotal"] == 1100
        assert totals["discount_amount"] == 0
        assert totals["total_without_vat"] == 1100
        assert totals["vat_amount"] == 220
        assert totals["final_total"] == 1320
    
    @allure.story("Расчёт стоимости")
    @allure.severity(allure.severity_level.NORMAL)
    @allure.title("Расчёт с максимальной скидкой")
    def test_max_discount_calculation(self):
        """Тест с максимальной скидкой 50%"""
        receipt = ReceiptGenerator()
        receipt.add_service("Персональная тренировка", 1, 2000)
        receipt.set_discount(50)
        
        totals = receipt.calculate_totals()
        
        assert totals["discount_amount"] == 1000
        assert totals["total_without_vat"] == 1000
        assert totals["vat_amount"] == 200
        assert totals["final_total"] == 1200


@allure.feature("Кассовый модуль")
class TestValidation:
    """Тесты валидации данных"""
    
    @allure.story("Валидация")
    @allure.severity(allure.severity_level.CRITICAL)
    @allure.title("Валидация отрицательной цены")
    def test_negative_price_validation(self):
        """Проверка валидации отрицательной цены"""
        receipt = ReceiptGenerator()
        
        with pytest.raises(ValueError, match="Цена должна быть положительной"):
            receipt.add_service("Бассейн", 1, -100)
    
    @allure.story("Валидация")
    @allure.severity(allure.severity_level.CRITICAL)
    @allure.title("Валидация пустой корзины")
    def test_empty_cart_validation(self):
        """Проверка валидации пустой корзины"""
        receipt = ReceiptGenerator()
        
        with pytest.raises(ValueError, match="Нельзя сформировать чек без услуг"):
            receipt.generate_receipt()
    
    @allure.story("Валидация")
    @allure.severity(allure.severity_level.CRITICAL)
    @allure.title("Валидация скидки больше 50%")
    def test_discount_exceeds_max(self):
        """Проверка валидации скидки более 50%"""
        receipt = ReceiptGenerator()
        receipt.add_service("Бассейн", 1, 500)
        
        with pytest.raises(ValueError, match="Скидка не может превышать 50%"):
            receipt.set_discount(75)
    
    @allure.story("Валидация")
    @allure.severity(allure.severity_level.NORMAL)
    @allure.title("Валидация отрицательной скидки")
    def test_negative_discount(self):
        """Проверка валидации отрицательной скидки"""
        receipt = ReceiptGenerator()
        receipt.add_service("Бассейн", 1, 500)
        
        with pytest.raises(ValueError, match="Скидка не может быть отрицательной"):
            receipt.set_discount(-10)
    
    @allure.story("Валидация")
    @allure.severity(allure.severity_level.NORMAL)
    @allure.title("Валидация нулевого количества")
    def test_zero_quantity_validation(self):
        """Проверка валидации нулевого количества"""
        receipt = ReceiptGenerator()
        
        with pytest.raises(ValueError, match="Количество должно быть положительным"):
            receipt.add_service("Бассейн", 0, 500)


@allure.feature("Кассовый модуль")
class TestPaymentMethods:
    """Тесты способов оплаты"""
    
    @allure.story("Расчёт стоимости")
    @allure.severity(allure.severity_level.NORMAL)
    @allure.title("Генерация чека с разными способами оплаты")
    @pytest.mark.parametrize("payment_method", [
        "Наличный расчёт",
        "Безналичный расчёт",
        "Карта лояльности"
    ])
    def test_different_payment_methods(self, payment_method):
        """Тест генерации чека с разными способами оплаты"""
        receipt = ReceiptGenerator()
        receipt.add_service("Бассейн", 1, 500)
        receipt.set_payment_method(payment_method)
        
        receipt_text = receipt.generate_receipt()
        
        assert payment_method in receipt_text
        assert "К ОПЛАТЕ:" in receipt_text
    
    @allure.story("Валидация")
    @allure.severity(allure.severity_level.NORMAL)
    @allure.title("Валидация недопустимого способа оплаты")
    def test_invalid_payment_method(self):
        """Тест валидации недопустимого способа оплаты"""
        receipt = ReceiptGenerator()
        
        with pytest.raises(ValueError, match="Недопустимый способ оплаты"):
            receipt.set_payment_method("Криптовалюта")


@allure.feature("Кассовый модуль")
class TestBoundaryCases:
    """Тесты граничных случаев"""
    
    @allure.story("Расчёт стоимости")
    @allure.severity(allure.severity_level.NORMAL)
    @allure.title("Чек с одной услугой")
    def test_single_service(self):
        """Тест чека с одной услугой"""
        receipt = ReceiptGenerator()
        receipt.add_service("Бассейн", 1, 500)
        
        totals = receipt.calculate_totals()
        
        assert totals["subtotal"] == 500
        assert totals["final_total"] == 600  # +20% НДС
    
    @allure.story("Расчёт стоимости")
    @allure.severity(allure.severity_level.NORMAL)
    @allure.title("Чек с максимальной скидкой 50%")
    def test_boundary_max_discount(self):
        """Тест граничного значения максимальной скидки"""
        receipt = ReceiptGenerator()
        receipt.add_service("Бассейн", 1, 1000)
        receipt.set_discount(50)
        
        totals = receipt.calculate_totals()
        
        assert totals["discount_amount"] == 500
        assert totals["total_without_vat"] == 500
        assert totals["vat_amount"] == 100
        assert totals["final_total"] == 600
    
    @allure.story("Расчёт стоимости")
    @allure.severity(allure.severity_level.NORMAL)
    @allure.title("Чек с минимальной ценой")
    def test_minimal_price(self):
        """Тест с минимальной ценой"""
        receipt = ReceiptGenerator()
        receipt.add_service("Шкафчик", 1, 10)
        
        totals = receipt.calculate_totals()
        
        assert totals["final_total"] == 12  # 10 + 20% НДС
    
    @allure.story("Расчёт стоимости")
    @allure.severity(allure.severity_level.TRIVIAL)
    @allure.title("Чек с очень длинным названием услуги")
    def test_long_service_name(self):
        """Тест с длинным названием услуги"""
        long_name = "Очень длинное название услуги для проверки форматирования"
        receipt = ReceiptGenerator()
        receipt.add_service(long_name, 1, 500)
        
        receipt_text = receipt.generate_receipt()
        
        # Проверяем, что название обрезается до 20 символов
        assert len(long_name) > 20
        assert long_name[:20] in receipt_text
    
    @allure.story("Расчёт стоимости")
    @allure.severity(allure.severity_level.NORMAL)
    @allure.title("Чек с нулевой скидкой и большим количеством услуг")
    def test_zero_discount_multiple_services(self):
        """Тест с нулевой скидкой и множеством услуг"""
        receipt = ReceiptGenerator()
        receipt.add_service("Бассейн", 3, 500)
        receipt.add_service("Тренажёрный зал", 2, 300)
        receipt.add_service("Групповые занятия", 4, 400)
        receipt.add_service("Шкафчик", 3, 150)
        receipt.set_discount(0)
        
        totals = receipt.calculate_totals()
        
        expected_subtotal = 3*500 + 2*300 + 4*400 + 3*150
        expected_vat = expected_subtotal * 0.20
        
        assert totals["subtotal"] == expected_subtotal
        assert totals["vat_amount"] == expected_vat
        assert totals["final_total"] == expected_subtotal + expected_vat
