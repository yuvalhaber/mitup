#!/usr/bin/env python3
"""
Israeli Invoice Calculator
מחשבון חשבוניות ישראלי

חישוב אוטומטי של חשבוניות עם מע"ם לפי החוק בישראל
"""

from typing import List, Dict
from datetime import datetime

# שיעור מע"ם בישראל
VAT_RATE = 0.17

class InvoiceItem:
    """פריט בחשבונית"""

    def __init__(self, description: str, quantity: float, unit_price: float):
        """
        יצירת פריט חדש

        Args:
            description: תיאור הפריט
            quantity: כמות
            unit_price: מחיר יחידה
        """
        self.description = description
        self.quantity = quantity
        self.unit_price = unit_price

    @property
    def total(self) -> float:
        """חישוב סה"כ לפריט"""
        return round(self.quantity * self.unit_price, 2)

    def __repr__(self) -> str:
        return f"{self.description}: {self.quantity} × ₪{self.unit_price} = ₪{self.total}"


class Invoice:
    """חשבונית"""

    def __init__(self, invoice_number: str, date: str = None):
        """
        יצירת חשבונית חדשה

        Args:
            invoice_number: מספר החשבונית
            date: תאריך (אם לא מסופק - תאריך היום)
        """
        self.invoice_number = invoice_number
        self.date = date or datetime.now().strftime("%d/%m/%Y")
        self.items: List[InvoiceItem] = []

    def add_item(self, description: str, quantity: float, unit_price: float):
        """
        הוספת פריט לחשבונית

        Args:
            description: תיאור הפריט
            quantity: כמות
            unit_price: מחיר יחידה
        """
        item = InvoiceItem(description, quantity, unit_price)
        self.items.append(item)
        return item

    @property
    def subtotal(self) -> float:
        """חישוב סכום ביניים (לפני מע"ם)"""
        return round(sum(item.total for item in self.items), 2)

    @property
    def vat_amount(self) -> float:
        """חישוב סכום מע"ם"""
        return round(self.subtotal * VAT_RATE, 2)

    @property
    def total(self) -> float:
        """חישוב סה"כ לתשלום (כולל מע"ם)"""
        return round(self.subtotal + self.vat_amount, 2)

    def calculate(self) -> Dict[str, float]:
        """
        חישוב מלא של החשבונית

        Returns:
            מילון עם כל הסכומים
        """
        return {
            'subtotal': self.subtotal,
            'vat_rate': VAT_RATE * 100,  # באחוזים
            'vat_amount': self.vat_amount,
            'total': self.total,
            'items_count': len(self.items)
        }

    def print_summary(self):
        """הדפסת סיכום החשבונית"""
        print(f"\n{'='*60}")
        print(f"חשבונית מספר: {self.invoice_number}")
        print(f"תאריך: {self.date}")
        print(f"{'='*60}\n")

        print("פריטים:")
        print(f"{'תיאור':<30} {'כמות':>8} {'מחיר':>10} {'סה\"כ':>10}")
        print("-" * 60)

        for item in self.items:
            print(f"{item.description:<30} {item.quantity:>8.2f} "
                  f"₪{item.unit_price:>9.2f} ₪{item.total:>9.2f}")

        print(f"\n{'='*60}")
        print(f"{'סכום ביניים:':<40} ₪{self.subtotal:>17,.2f}")
        print(f"{'מע\"ם (17%):':<40} ₪{self.vat_amount:>17,.2f}")
        print(f"{'-'*60}")
        print(f"{'סה\"כ לתשלום:':<40} ₪{self.total:>17,.2f}")
        print(f"{'='*60}\n")


def calculate_with_vat(amount: float) -> Dict[str, float]:
    """
    חישוב מהיר של מע"ם מסכום

    Args:
        amount: סכום לפני מע"ם

    Returns:
        מילון עם הסכומים
    """
    vat = round(amount * VAT_RATE, 2)
    total = round(amount + vat, 2)

    return {
        'subtotal': amount,
        'vat_amount': vat,
        'total': total
    }


def reverse_calculate_vat(total_with_vat: float) -> Dict[str, float]:
    """
    חישוב מע"ם מסכום שכבר כולל מע"ם (חישוב לאחור)

    Args:
        total_with_vat: סכום כולל מע"ם

    Returns:
        מילון עם הסכומים
    """
    subtotal = round(total_with_vat / (1 + VAT_RATE), 2)
    vat = round(total_with_vat - subtotal, 2)

    return {
        'subtotal': subtotal,
        'vat_amount': vat,
        'total': total_with_vat
    }


def format_currency(amount: float) -> str:
    """עיצוב סכום כסף בפורמט ישראלי"""
    return f"₪{amount:,.2f}"


# ===== דוגמאות שימוש =====

def example_1():
    """דוגמא 1: חשבונית פשוטה"""
    print("\n" + "="*60)
    print("דוגמא 1: חשבונית פשוטה לעיצוב גרפי")
    print("="*60)

    invoice = Invoice("2026-001", "16/01/2026")
    invoice.add_item("עיצוב לוגו", 1, 2500)
    invoice.add_item("עיצוב כרטיסי ביקור", 1, 800)

    invoice.print_summary()


def example_2():
    """דוגמא 2: חשבונית עם מספר פריטים"""
    print("\n" + "="*60)
    print("דוגמא 2: חשבונית חנות בגדים")
    print("="*60)

    invoice = Invoice("1547")
    invoice.add_item("חולצות", 2, 129)
    invoice.add_item("ג'ינס", 1, 299)
    invoice.add_item("ג'קט", 1, 450)

    invoice.print_summary()


def example_3():
    """דוגמא 3: חישוב מהיר"""
    print("\n" + "="*60)
    print("דוגמא 3: חישוב מהיר של מע\"ם")
    print("="*60)

    amount = 5000
    result = calculate_with_vat(amount)

    print(f"\nסכום לפני מע\"ם: {format_currency(result['subtotal'])}")
    print(f"מע\"ם (17%):      {format_currency(result['vat_amount'])}")
    print(f"סה\"כ לתשלום:    {format_currency(result['total'])}")


def example_4():
    """דוגמא 4: חישוב לאחור"""
    print("\n" + "="*60)
    print("דוגמא 4: חישוב מע\"ם מסכום כולל")
    print("="*60)

    total_with_vat = 1170
    result = reverse_calculate_vat(total_with_vat)

    print(f"\nסכום כולל מע\"ם:  {format_currency(result['total'])}")
    print(f"סכום לפני מע\"ם:  {format_currency(result['subtotal'])}")
    print(f"מע\"ם (17%):       {format_currency(result['vat_amount'])}")


def main():
    """הרצת כל הדוגמאות"""
    print("\n" + "="*60)
    print("מחשבון חשבוניות ישראלי")
    print("Israeli Invoice Calculator")
    print("="*60)

    # הרצת כל הדוגמאות
    example_1()
    example_2()
    example_3()
    example_4()

    print("\n" + "="*60)
    print("לשימוש בקוד:")
    print("="*60)
    print("""
# יצירת חשבונית חדשה
invoice = Invoice("2026-001", "16/01/2026")

# הוספת פריטים
invoice.add_item("שירות ייעוץ", 10, 500)
invoice.add_item("הכנת מסמך", 1, 1200)

# הדפסת סיכום
invoice.print_summary()

# קבלת הנתונים
data = invoice.calculate()
print(f"סה\\\"כ: {data['total']}")

# חישוב מהיר
result = calculate_with_vat(1000)
print(f"סה\\\"כ עם מע\\\"ם: {result['total']}")
    """)


if __name__ == "__main__":
    main()
