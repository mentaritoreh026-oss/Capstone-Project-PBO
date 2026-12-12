from __future__ import annotations

from exceptions.custom_exceptions import InvalidStockError
from models.product_part import Customer, Product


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
        self.customer: Customer = customer  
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
        """Bangun ulang Order. customer dan products (kunci: product_id)
        diberikan dari luar karena itu aggregation."""
        order = cls(data["order_id"], customer)
        for item_data in data["items"]:
            product = products[item_data["product_id"]]
            order.add_item(product, item_data["quantity"])
        return order