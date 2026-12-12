from abc import ABC, abstractmethod


class PaymentGateway(ABC):
    """Kelas abstrak dasar untuk semua metode pembayaran."""

    def __init__(self) -> None:
        pass

    @abstractmethod
    def process_payment(self, amount: float) -> bool:
        """Proses pembayaran sebesar `amount`.

        Return True jika berhasil, raise PaymentFailedError jika gagal.
        """
