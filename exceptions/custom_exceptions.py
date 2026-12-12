"""Hierarki custom exception aplikasi toko."""


class StoreError(Exception):
    """Induk semua error toko."""


class InvalidPriceError(StoreError):
    """Harga tidak valid (negatif)."""


class InvalidStockError(StoreError):
    """Stok atau jumlah tidak valid."""


class InsufficientStockError(StoreError):
    """Stok tidak mencukupi."""


class PaymentFailedError(StoreError):
    """Pembayaran gagal."""
