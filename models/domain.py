"""Kelas-kelas konkret domain E-Commerce.

Isi file ini (gabungan bagian Anggota 1, 2, dan 3):
- CreditCardPayment, EWalletPayment : pewarisan dari PaymentGateway
- Product, Customer                 : enkapsulasi, classmethod, staticmethod
- OrderItem, Order                  : composition dan aggregation
"""

from __future__ import annotations

from exceptions.custom_exceptions import (
    InsufficientStockError,
    InvalidPriceError,
    InvalidStockError,
    PaymentFailedError,
)
from models.base import PaymentGateway


# ======================================================================
# Pembayaran (Anggota 1): pewarisan dari PaymentGateway
# ======================================================================
class CreditCardPayment(PaymentGateway):
    """Pembayaran dengan kartu kredit (dibatasi credit limit)."""

    def __init__(self, card_number: str, credit_limit: float) -> None:
        super().__init__()
        self.card_number: str = card_number
        self.credit_limit: float = credit_limit

    def process_payment(self, amount: float) -> bool:
        if amount <= 0:
            raise ValueError("Jumlah pembayaran harus lebih dari 0.")
        if amount > self.credit_limit:
            raise PaymentFailedError(
                f"Limit kartu tidak cukup: limit {self.credit_limit}, "
                f"tagihan {amount}."
            )
        self.credit_limit -= amount
        return True

    def to_dict(self) -> dict:
        return {
            "type": "credit_card",
            "card_number": self.card_number,
            "credit_limit": self.credit_limit,
        }

    @classmethod
    def from_dict(cls, data: dict) -> CreditCardPayment:
        return cls(
            card_number=data["card_number"],
            credit_limit=data["credit_limit"],
        )


class EWalletPayment(PaymentGateway):
    """Pembayaran dengan e-wallet (dibatasi saldo)."""

    def __init__(self, wallet_id: str, balance: float) -> None:
        super().__init__()
        self.wallet_id: str = wallet_id
        self.balance: float = balance

    def process_payment(self, amount: float) -> bool:
        if amount <= 0:
            raise ValueError("Jumlah pembayaran harus lebih dari 0.")
        if amount > self.balance:
            raise PaymentFailedError(
                f"Saldo tidak cukup: saldo {self.balance}, tagihan {amount}."
            )
        self.balance -= amount
        return True

    def to_dict(self) -> dict:
        return {
            "type": "e_wallet",
            "wallet_id": self.wallet_id,
            "balance": self.balance,
        }

    @classmethod
    def from_dict(cls, data: dict) -> EWalletPayment:
        return cls(
            wallet_id=data["wallet_id"],
            balance=data["balance"],
        )


# ======================================================================
# Produk dan Pelanggan (Anggota 2): enkapsulasi dan jenis method
# ======================================================================
class Product:
    """Produk toko dengan harga dan stok yang divalidasi."""

    def __init__(
        self, product_id: str, name: str, price: float, stock: int
    ) -> None:
        self.product_id: str = product_id
        self.name: str = name
        self.__price: float = 0.0
        self.__stock: int = 0
        # Lewat setter supaya validasi ikut berjalan
        self.price = price
        self.stock = stock

    # ----- getter / setter price -----
    @property
    def price(self) -> float:
        return self.__price

    @price.setter
    def price(self, value: float) -> None:
        if value < 0:
            raise InvalidPriceError("Harga tidak boleh negatif.")
        self.__price = value

    # ----- getter / setter stock -----
    @property
    def stock(self) -> int:
        return self.__stock

    @stock.setter
    def stock(self, value: int) -> None:
        if value < 0:
            raise InvalidStockError("Stok tidak boleh negatif.")
        self.__stock = value

    def reduce_stock(self, qty: int) -> None:
        """Kurangi stok sebanyak qty.

        Raise jika qty tidak valid atau stok kurang.
        """
        if qty <= 0:
            raise InvalidStockError("Jumlah harus lebih dari 0.")
        if qty > self.__stock:
            raise InsufficientStockError(
                f"Stok tidak cukup: tersedia {self.__stock}, diminta {qty}."
            )
        self.__stock -= qty

    @classmethod
    def create_discounted_product(
        cls,
        product_id: str,
        name: str,
        price: float,
        stock: int,
        discount_percent: float,
    ) -> Product:
        """Buat produk dengan harga setelah diskon."""
        if not 0 <= discount_percent <= 100:
            raise InvalidPriceError("Diskon harus antara 0 dan 100 persen.")
        discounted_price = price * (1 - discount_percent / 100)
        return cls(product_id, name, discounted_price, stock)

    @staticmethod
    def calculate_tax(amount: float, rate: float = 0.11) -> float:
        """Hitung pajak dari amount (default PPN 11%)."""
        return amount * rate

    def to_dict(self) -> dict:
        return {
            "product_id": self.product_id,
            "name": self.name,
            "price": self.__price,
            "stock": self.__stock,
        }

    @classmethod
    def from_dict(cls, data: dict) -> Product:
        return cls(
            product_id=data["product_id"],
            name=data["name"],
            price=data["price"],
            stock=data["stock"],
        )


class Customer:
    """Data pelanggan."""

    def __init__(self, customer_id: str, name: str, email: str) -> None:
        self.customer_id: str = customer_id
        self.name: str = name
        self.email: str = email

    def to_dict(self) -> dict:
        return {
            "customer_id": self.customer_id,
            "name": self.name,
            "email": self.email,
        }

    @classmethod
    def from_dict(cls, data: dict) -> Customer:
        return cls(
            customer_id=data["customer_id"],
            name=data["name"],
            email=data["email"],
        )


# ======================================================================
# Pesanan (Anggota 3): composition dan aggregation
# ======================================================================
class OrderItem:
    """Satu baris pesanan: produk + jumlah."""

    def __init__(self, product: Product, quantity: int) -> None:
        if quantity <= 0:
            raise InvalidStockError("Jumlah pesanan harus lebih dari 0.")
        self.product: Product = product
        self.quantity: int = quantity

    def get_subtotal(self) -> float:
        return self.product.price * self.quantity

    def to_dict(self) -> dict:
        return {
            "product_id": self.product.product_id,
            "quantity": self.quantity,
        }

    @classmethod
    def from_dict(cls, data: dict, product: Product) -> OrderItem:
        return cls(product, data["quantity"])


class Order:
    """Pesanan milik satu customer, berisi banyak OrderItem."""

    def __init__(self, order_id: str, customer: Customer) -> None:
        self.order_id: str = order_id
        self.customer: Customer = customer  # aggregation: dari luar
        self.__items: list[OrderItem] = []

    @property
    def items(self) -> list[OrderItem]:
        """Salinan daftar item (supaya list asli tidak diubah dari luar)."""
        return list(self.__items)

    def add_item(self, product: Product, qty: int) -> None:
        # composition: OrderItem dibuat DI DALAM Order
        self.__items.append(OrderItem(product, qty))

    def get_total(self) -> float:
        """Total semua item, belum termasuk pajak."""
        return sum(item.get_subtotal() for item in self.__items)

    def to_dict(self) -> dict:
        return {
            "order_id": self.order_id,
            "customer_id": self.customer.customer_id,
            "items": [item.to_dict() for item in self.__items],
            "total": self.get_total(),
        }

    @classmethod
    def from_dict(
        cls,
        data: dict,
        customer: Customer,
        products: dict[str, Product],
    ) -> Order:
        """Bangun ulang Order.

        customer dan products (kunci: product_id) diberikan dari luar
        karena itu aggregation.
        """
        order = cls(data["order_id"], customer)
        for item_data in data["items"]:
            product = products[item_data["product_id"]]
            order.add_item(product, item_data["quantity"])
        return order
