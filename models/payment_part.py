from __future__ import annotations

from models.base import PaymentGateway
from exceptions.custom_exceptions import PaymentFailedError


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