# Capstone Project PBO
# Capstone Project PBO: E-Commerce Inventory & Order Processing

Capstone Project mata kuliah **Pemrograman Berorientasi Objek (CSP2171)**,
Teknik Informatika, Universitas Sam Ratulangi. Studi kasus **Opsi B**:
sistem pengelolaan stok barang dan pemrosesan pesanan toko online.
Dibangun dengan **Python 3.12** tanpa library tambahan.

## Fitur

- Melihat daftar produk beserta harga dan stok
- Membuat pesanan (beberapa item) dan membayar dengan kartu kredit atau e-wallet
- Pajak PPN 11% dihitung otomatis
- Stok berkurang setelah pembayaran berhasil
- Riwayat pesanan, produk, dan pelanggan tersimpan di `data/app_data.json`
- Menu demo penanganan error: harga negatif, stok kurang, saldo kurang

## Cara Menjalankan

```bash
git clone https://github.com/mentaritoreh026-oss/Capstone-Project-PBO.git
cd Capstone-Project-PBO
python main.py
```

Tidak ada dependensi yang perlu dipasang. Gunakan Python 3.12 atau lebih baru.

## Struktur Proyek

```
Capstone-Project-PBO/
├── models/
│   ├── __init__.py
│   ├── base.py            # PaymentGateway (kelas abstrak)
│   ├── domain.py          # kelas konkret, composition, aggregation
│   └── services.py        # OrderService (alur bisnis)
├── exceptions/
│   ├── __init__.py
│   └── custom_exceptions.py   # hierarki custom exception
├── storage/
│   ├── __init__.py
│   └── persistence.py     # simpan dan muat JSON (pathlib + json)
├── data/
│   └── app_data.json      # data tersimpan
└── main.py                # titik masuk, menu interaktif
```

## Penerapan Konsep PBO

| Konsep | Penerapan | Lokasi |
|---|---|---|
| Abstraksi | `PaymentGateway(ABC)` dengan `@abstractmethod process_payment()` | `models/base.py` |
| Pewarisan | `CreditCardPayment` dan `EWalletPayment` memakai `super().__init__()` dan override `process_payment()` | `models/domain.py` |
| Composition | `Order` membuat `OrderItem` sendiri di dalam `add_item()` | `models/domain.py` |
| Aggregation | `Order` menerima `Customer`, `OrderItem` menerima `Product`, `OrderService` menerima `PaymentGateway` dari luar | `models/domain.py`, `models/services.py` |
| Enkapsulasi | `Product.__price` dan `Product.__stock` private, diakses lewat getter dan setter yang menolak nilai negatif | `models/domain.py` |
| Instance method | `reduce_stock()`, `get_subtotal()`, `place_order()` | `models/` |
| Class method | `Product.create_discounted_product()`, `from_dict()` | `models/domain.py` |
| Static method | `Product.calculate_tax()` | `models/domain.py` |
| Custom exception | `StoreError` dan empat turunannya | `exceptions/custom_exceptions.py` |
| try-except-else-finally | alur `OrderService.place_order()` | `models/services.py` |
| Persistensi | `save_data()` dan `load_data()` ke JSON dengan `pathlib.Path` | `storage/persistence.py` |
| Type hints | seluruh method dan atribut | semua modul |

## Hierarki Exception

```
Exception
└── StoreError
    ├── InvalidPriceError        harga negatif
    ├── InvalidStockError        stok atau jumlah tidak valid
    ├── InsufficientStockError   stok tidak mencukupi
    └── PaymentFailedError       saldo atau limit tidak cukup
```

## Alur Pemrosesan Pesanan

`OrderService.place_order()` menjalankan urutan berikut dalam blok
`try-except-else-finally`:

1. Cek pesanan tidak kosong dan stok cukup
2. Hitung total + pajak
3. Proses pembayaran lewat `PaymentGateway`
4. Kurangi stok setiap produk
5. Simpan pesanan ke JSON

Jika salah satu langkah gagal, pesan error ditampilkan dan stok tidak berubah.

## Class Diagram

```mermaid
classDiagram
    direction BT
    Exception <|-- StoreError
    StoreError <|-- InvalidPriceError
    StoreError <|-- InvalidStockError
    StoreError <|-- InsufficientStockError
    StoreError <|-- PaymentFailedError

    class PaymentGateway {
        <<abstract>>
        +process_payment(amount float) bool*
    }
    class CreditCardPayment {
        +card_number str
        +credit_limit float
        +process_payment(amount float) bool
        +from_dict(data dict)$ CreditCardPayment
    }
    class EWalletPayment {
        +wallet_id str
        +balance float
        +process_payment(amount float) bool
        +from_dict(data dict)$ EWalletPayment
    }
    PaymentGateway <|-- CreditCardPayment
    PaymentGateway <|-- EWalletPayment

    class Product {
        +product_id str
        +name str
        -price float
        -stock int
        +reduce_stock(qty int) None
        +create_discounted_product(...)$ Product
        +calculate_tax(amount float, rate float)$ float
    }
    class Customer {
        +customer_id str
        +name str
        +email str
    }
    class OrderItem {
        +product Product
        +quantity int
        +get_subtotal() float
    }
    class Order {
        +order_id str
        +customer Customer
        -items list
        +add_item(product Product, qty int) None
        +get_total() float
    }
    class OrderService {
        +payment PaymentGateway
        +place_order(order Order) bool
    }
    Order *-- OrderItem : composition
    Order o-- Customer : aggregation
    OrderItem o-- Product : aggregation
    OrderService o-- PaymentGateway : aggregation
    OrderService ..> Order : uses
```

Versi gambar tersedia di `docs/class_diagram.png`.

## Pembagian Tugas

| Anggota | Tanggung jawab |
|---|---|
| Anggota 1 | `PaymentGateway`, `CreditCardPayment`, `EWalletPayment`, penyimpanan JSON |
| Anggota 2 | `Product`, `Customer` (enkapsulasi, classmethod, staticmethod) |
| Anggota 3 | `OrderItem`, `Order`, `OrderService` (composition, aggregation, alur bisnis) |
| Anggota 4 | custom exception, integrasi `domain.py`, `main.py`, pengujian, dokumentasi |

Isi nama anggota: _(lengkapi sebelum dikumpulkan)_
