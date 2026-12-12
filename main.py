"""Titik masuk aplikasi E-Commerce Inventory & Order Processing."""

from __future__ import annotations

from exceptions.custom_exceptions import StoreError
from models.base import PaymentGateway
from models.domain import (
    CreditCardPayment,
    Customer,
    EWalletPayment,
    Order,
    Product,
)
from models.services import OrderService
from storage.persistence import load_data, save_data


# ----------------------------------------------------------------------
# Data awal dan persistensi
# ----------------------------------------------------------------------
def seed_products() -> dict[str, Product]:
    """Produk contoh jika belum ada data tersimpan."""
    products = [
        Product("P001", "Laptop Gaming", 12_000_000, 5),
        Product("P002", "Mouse Wireless", 150_000, 20),
        Product("P003", "Keyboard Mekanik", 600_000, 10),
        # Alternative constructor (classmethod): harga diskon 20%
        Product.create_discounted_product("P004", "Headset", 500_000, 8, 20),
    ]
    return {product.product_id: product for product in products}


def seed_customers() -> dict[str, Customer]:
    """Pelanggan contoh jika belum ada data tersimpan."""
    customers = [
        Customer("C001", "Tari", "tari@example.com"),
        Customer("C002", "Budi", "budi@example.com"),
    ]
    return {customer.customer_id: customer for customer in customers}


def load_state() -> tuple[dict[str, Product], dict[str, Customer]]:
    """Muat produk dan pelanggan dari JSON; pakai data awal jika kosong."""
    data = load_data()
    products = {
        item["product_id"]: Product.from_dict(item)
        for item in data.get("products", [])
    }
    customers = {
        item["customer_id"]: Customer.from_dict(item)
        for item in data.get("customers", [])
    }
    return products or seed_products(), customers or seed_customers()


def save_state(
    products: dict[str, Product], customers: dict[str, Customer]
) -> None:
    """Simpan produk dan pelanggan, tanpa menghapus riwayat pesanan."""
    data = load_data()
    data["products"] = [p.to_dict() for p in products.values()]
    data["customers"] = [c.to_dict() for c in customers.values()]
    save_data(data)


# ----------------------------------------------------------------------
# Fungsi bantu tampilan dan input
# ----------------------------------------------------------------------
def format_rupiah(amount: float) -> str:
    return f"Rp{amount:,.0f}".replace(",", ".")


def ask_number(prompt: str) -> float:
    """Minta angka; ulangi sampai valid."""
    while True:
        try:
            return float(input(prompt).strip())
        except ValueError:
            print("  Masukan harus berupa angka. Coba lagi.")


def show_products(products: dict[str, Product]) -> None:
    print("\n=== DAFTAR PRODUK ===")
    for product in products.values():
        print(
            f"{product.product_id} | {product.name:<18} | "
            f"{format_rupiah(product.price):>14} | stok: {product.stock}"
        )


def choose_customer(customers: dict[str, Customer]) -> Customer | None:
    print("\nPilih pelanggan:")
    for customer in customers.values():
        print(f"  {customer.customer_id} - {customer.name}")
    customer_id = input("ID pelanggan: ").strip().upper()
    customer = customers.get(customer_id)
    if customer is None:
        print("  Pelanggan tidak ditemukan.")
    return customer


def choose_payment() -> PaymentGateway | None:
    print("\nMetode pembayaran:")
    print("  1. Kartu kredit")
    print("  2. E-wallet")
    choice = input("Pilih (1/2): ").strip()
    if choice == "1":
        limit = ask_number("Limit kartu (Rp): ")
        return CreditCardPayment("4111-1111-1111-1111", limit)
    if choice == "2":
        balance = ask_number("Saldo e-wallet (Rp): ")
        return EWalletPayment("EW-0001", balance)
    print("  Pilihan tidak valid.")
    return None


# ----------------------------------------------------------------------
# Menu utama
# ----------------------------------------------------------------------
def next_order_id() -> str:
    return f"ORD-{len(load_data().get('orders', [])) + 1:03d}"


def create_order_flow(
    products: dict[str, Product], customers: dict[str, Customer]
) -> None:
    customer = choose_customer(customers)
    if customer is None:
        return

    order = Order(next_order_id(), customer)  # aggregation: customer dari luar
    show_products(products)
    while True:
        product_id = input("\nID produk (kosong = selesai): ").strip().upper()
        if not product_id:
            break
        product = products.get(product_id)
        if product is None:
            print("  Produk tidak ditemukan.")
            continue
        qty = int(ask_number("Jumlah: "))
        try:
            order.add_item(product, qty)
            print(f"  + {product.name} x{qty} ditambahkan.")
        except StoreError as error:
            print(f"  Gagal menambah item: {error}")

    payment = choose_payment()
    if payment is None:
        return

    service = OrderService(payment)
    if service.place_order(order):
        save_state(products, customers)


def show_orders() -> None:
    orders = load_data().get("orders", [])
    print("\n=== RIWAYAT PESANAN ===")
    if not orders:
        print("Belum ada pesanan.")
        return
    for order in orders:
        print(
            f"{order['order_id']} | pelanggan {order['customer_id']} | "
            f"{len(order['items'])} item | "
            f"subtotal {format_rupiah(order['total'])}"
        )


def demo_errors() -> None:
    """Tiga skenario error untuk presentasi."""
    print("\n=== DEMO PENANGANAN ERROR ===")
    customer = Customer("DEMO", "Pelanggan Demo", "demo@example.com")

    print("\n[1] Harga negatif")
    try:
        Product("X001", "Barang Rusak", -5000, 3)
    except StoreError as error:
        print(f"  Ditangkap {type(error).__name__}: {error}")

    print("\n[2] Stok kurang (stok 2, pesan 5)")
    barang = Product("X002", "Barang Demo", 10_000, 2)
    order = Order("DEMO-001", customer)
    order.add_item(barang, 5)
    OrderService(EWalletPayment("EW-DEMO", 1_000_000)).place_order(order)

    print("\n[3] Saldo e-wallet kurang (saldo 1.000, tagihan lebih besar)")
    order = Order("DEMO-002", customer)
    order.add_item(barang, 2)
    OrderService(EWalletPayment("EW-DEMO", 1_000)).place_order(order)
    print(f"  Stok '{barang.name}' tetap {barang.stock} (tidak berkurang).")


def main() -> None:
    products, customers = load_state()
    menu = (
        "\n===== TOKO ONLINE =====\n"
        "1. Lihat produk\n"
        "2. Buat pesanan\n"
        "3. Riwayat pesanan\n"
        "4. Demo error\n"
        "0. Keluar"
    )
    while True:
        print(menu)
        choice = input("Pilih menu: ").strip()
        if choice == "1":
            show_products(products)
        elif choice == "2":
            create_order_flow(products, customers)
        elif choice == "3":
            show_orders()
        elif choice == "4":
            demo_errors()
        elif choice == "0":
            save_state(products, customers)
            print("Terima kasih!")
            break
        else:
            print("Menu tidak valid.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nProgram dihentikan.")
