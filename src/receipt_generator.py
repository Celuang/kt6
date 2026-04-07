from datetime import datetime
from typing import List, Dict
from dataclasses import dataclass
import allure


@dataclass
class ServiceItem:
    name: str
    quantity: int
    price: float
    
    def __post_init__(self):
        if self.quantity <= 0:
            raise ValueError("Количество должно быть положительным")
        if self.price < 0:
            raise ValueError("Цена не может быть отрицательной")
    
    @property
    def total(self) -> float:
        return self.quantity * self.price


class ReceiptGenerator:
    
    VAT_RATE = 0.20
    MAX_DISCOUNT = 50
    
    def __init__(self, receipt_number: int = None):
        self.services: List[ServiceItem] = []
        self.receipt_number = receipt_number or self._generate_receipt_number()
        self.discount_percent: float = 0.0
        self.payment_method: str = "Наличный расчёт"
        
    def _generate_receipt_number(self) -> int:
        return int(datetime.now().strftime("%d%H%M%S")) + hash(datetime.now()) % 10000
    
    @allure.step("Добавление услуги в чек")
    def add_service(self, name: str, quantity: int, price: float) -> None:
        if not name or not isinstance(name, str):
            raise ValueError("Название услуги не может быть пустым")
        if quantity <= 0:
            raise ValueError("Количество должно быть положительным")
        if price <= 0:
            raise ValueError("Цена должна быть положительной")
        
        service = ServiceItem(name, quantity, price)
        self.services.append(service)
        allure.attach(f"Добавлено: {name} x{quantity} = {service.total} руб.", "Результат", allure.attachment_type.TEXT)
    
    @allure.step("Установка скидки на чек")
    def set_discount(self, discount_percent: float) -> None:
        if discount_percent < 0:
            raise ValueError("Скидка не может быть отрицательной")
        if discount_percent > self.MAX_DISCOUNT:
            raise ValueError(f"Скидка не может превышать {self.MAX_DISCOUNT}%")
        
        self.discount_percent = discount_percent
        allure.attach(f"Установлена скидка: {discount_percent}%", "Скидка", allure.attachment_type.TEXT)
    
    @allure.step("Выбор способа оплаты")
    def set_payment_method(self, method: str) -> None:
        valid_methods = ["Наличный расчёт", "Безналичный расчёт", "Карта лояльности"]
        if method not in valid_methods:
            raise ValueError(f"Недопустимый способ оплаты. Доступны: {valid_methods}")
        
        self.payment_method = method
    
    @allure.step("Расчёт итоговой суммы")
    def calculate_totals(self) -> Dict[str, float]:
        subtotal = sum(service.total for service in self.services)
        discount_amount = subtotal * (self.discount_percent / 100)
        total_without_vat = subtotal - discount_amount
        vat_amount = total_without_vat * self.VAT_RATE
        final_total = total_without_vat + vat_amount
        
        allure.attach(f"Подытог: {subtotal} руб.", "Сумма", allure.attachment_type.TEXT)
        allure.attach(f"Скидка: {discount_amount} руб.", "Сумма", allure.attachment_type.TEXT)
        allure.attach(f"Итого без НДС: {total_without_vat} руб.", "Сумма", allure.attachment_type.TEXT)
        allure.attach(f"НДС ({self.VAT_RATE*100}%): {vat_amount} руб.", "Сумма", allure.attachment_type.TEXT)
        allure.attach(f"Итого к оплате: {final_total} руб.", "Сумма", allure.attachment_type.TEXT)
        
        return {
            "subtotal": subtotal,
            "discount_amount": discount_amount,
            "total_without_vat": total_without_vat,
            "vat_amount": vat_amount,
            "final_total": final_total
        }
    
    @allure.step("Генерация текстового чека")
    def generate_receipt(self) -> str:
        if not self.services:
            raise ValueError("Нельзя сформировать чек без услуг")
        
        totals = self.calculate_totals()
        current_time = datetime.now()
        
        receipt_lines = [
            'СПОРТИВНЫЙ КОМПЛЕКС "ОЛИМПИЯ"',
            f'Дата: {current_time.strftime("%d.%m.%Y %H:%M")}    Чек : {self.receipt_number}',
            '-' * 41,
            f'{"Услуга":<20} {"Кол-во":>6} {"Цена":>6} {"Сумма":>7}',
            '-' * 41
        ]
        
        for service in self.services:
            receipt_lines.append(
                f'{service.name[:20]:<20} {service.quantity:>6} {service.price:>6.0f} {service.total:>7.0f}'
            )
        
        receipt_lines.append('-' * 41)
        receipt_lines.append(f'Подытог:{"":>32} {totals["subtotal"]:>7.0f}')
        
        if self.discount_percent > 0:
            receipt_lines.append(f'Скидка ({self.discount_percent:.0f}%):{"":>24} -{totals["discount_amount"]:>6.0f}')
        
        receipt_lines.append(f'Итого без НДС:{"":>26} {totals["total_without_vat"]:>7.0f}')
        receipt_lines.append(f'НДС ({self.VAT_RATE*100:.0f}%):{"":>28} {totals["vat_amount"]:>7.0f}')
        receipt_lines.append('=' * 41)
        receipt_lines.append(f'К ОПЛАТЕ:{"":>30} {totals["final_total"]:>7.2f} ')
        receipt_lines.append(f'Способ оплаты: {self.payment_method}')
        receipt_lines.append('Спасибо за визит!')
        receipt_lines.append('=' * 41)
        
        receipt_text = '\n'.join(receipt_lines)
        allure.attach(receipt_text, "Сформированный чек", allure.attachment_type.TEXT)
        
        return receipt_text
    
    def clear(self) -> None:
        self.services.clear()
        self.discount_percent = 0.0
