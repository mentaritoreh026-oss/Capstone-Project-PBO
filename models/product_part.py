from __future__ import annotations

from exceptions.custom_exceptions import (
    InsufficientStockError,
    InvalidPriceError,
    InvalidStockError,
)


class Product:
    """Produk toko dengan harga dan stok yang divalidasi."""

    def __init__(self, product_id: str, name: str, price: float, stock: int) -> None:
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
        """Kurangi stok sebanyak qty. Raise jika qty tidak valid atau stok kurang."""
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