from __future__ import annotations

from exceptions.custom_exceptions import (
    InsufficientStockError,
    InvalidStockError,
    StoreError,
)
from models.base import PaymentGateway
from models.domain import Order, Product
from storage.persistence import load_data, save_data


class OrderService:
    """Alur bisnis pemesanan."""

    def __init__(self, payment: PaymentGateway) -> None:
        self.payment: PaymentGateway = payment

    def place_order(self, order: Order) -> bool:
        """Urutan: cek stok > hitung total + pajak > bayar
        > kurangi stok > simpan. Return True jika sukses."""
        success: bool = False
        try:
            # 1. Cek semua stok
            if not order.items:
                raise InvalidStockError("Pesanan kosong.")
            for item in order.items:
                if item.quantity > item.product.stock:
                    raise InsufficientStockError(
                        f"Stok '{item.product.name}' tidak cukup: "
                        f"tersedia {item.product.stock}, "
                        f"diminta {item.quantity}."
                    )

            # 2. Total + pajak
            total: float = order.get_total()
            grand_total: float = total + Product.calculate_tax(total)

            # 3. Bayar
            self.payment.process_payment(grand_total)

            # 4. Kurangi stok
            for item in order.items:
                item.product.reduce_stock(item.quantity)

            # 5. Simpan
            data: dict = load_data()
            data.setdefault("orders", []).append(order.to_dict())
            save_data(data)
        except (StoreError, OSError, ValueError) as error:
            print(f"Pesanan {order.order_id} gagal: {error}")
        else:
            print(
                f"Pesanan {order.order_id} berhasil. "
                f"Total bayar: {grand_total}"
            )
            success = True
        finally:
            print(f"Proses pesanan {order.order_id} selesai.")
        return success
