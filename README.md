<div align="center">

# 🛒 Toko Online: E-Commerce Inventory & Order Processing

**Capstone Project Pemrograman Berorientasi Objek (CSP2171)**
Teknik Informatika · Fakultas Teknik · Universitas Sam Ratulangi

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Paradigma](https://img.shields.io/badge/Paradigma-OOP-8A2BE2)
![Dependensi](https://img.shields.io/badge/Dependensi-tanpa_library_tambahan-2EA44F)
![Gaya Kode](https://img.shields.io/badge/Gaya_kode-PEP_8-1F6FEB)
![Studi Kasus](https://img.shields.io/badge/Studi_kasus-Opsi_B-F59E0B)

*Aplikasi konsol modular untuk mengelola stok barang, memproses pesanan, dan menangani pembayaran,
dibangun dengan empat pilar OOP, custom exception, dan penyimpanan data ke JSON.*

[Fitur](#-fitur) · [Cara Menjalankan](#-cara-menjalankan) · [Konsep PBO](#-penerapan-konsep-pbo) · [Class Diagram](#-class-diagram) · [Tim](#-tim-pengembang)

</div>

---

## ✨ Fitur

| | Fitur | Keterangan |
|---|---|---|
| 📦 | **Katalog produk** | Daftar produk lengkap dengan harga dan stok, termasuk produk diskon |
| 🧾 | **Pemesanan** | Satu pesanan bisa berisi banyak item, total dan PPN 11% dihitung otomatis |
| 💳 | **Dua metode bayar** | Kartu kredit (dibatasi limit) dan e-wallet (dibatasi saldo) |
| 🛡️ | **Penanganan error** | Harga negatif, stok kurang, dan saldo kurang ditangani tanpa membuat program berhenti |
| 💾 | **Data permanen** | Produk, pelanggan, stok, dan riwayat pesanan tersimpan di `data/app_data.json` |
| 🎬 | **Mode demo** | Menu khusus untuk memperagakan tiga skenario error saat presentasi |

---

## 🚀 Cara Menjalankan

```bash
git clone https://github.com/mentaritoreh026-oss/Capstone-Project-PBO.git
cd Capstone-Project-PBO
python main.py
```

> **Prasyarat:** Python 3.12 atau lebih baru. Tidak ada library yang perlu dipasang.

### 🖥️ Contoh Tampilan

```text
===== TOKO ONLINE =====
1. Lihat produk
2. Buat pesanan
3. Riwayat pesanan
4. Demo error
0. Keluar
Pilih menu:
```

<details>
<summary><b>🎬 Lihat hasil menu "Demo error"</b></summary>

```text
=== DEMO PENANGANAN ERROR ===

[1] Harga negatif
  Ditangkap InvalidPriceError: Harga tidak boleh negatif.

[2] Stok kurang (stok 2, pesan 5)
Pesanan DEMO-001 gagal: Stok 'Barang Demo' tidak cukup: tersedia 2, diminta 5.
Proses pesanan DEMO-001 selesai.

[3] Saldo e-wallet kurang (saldo 1.000, tagihan lebih besar)
Pesanan DEMO-002 gagal: Saldo tidak cukup: saldo 1000, tagihan 22200.0.
Proses pesanan DEMO-002 selesai.
  Stok 'Barang Demo' tetap 2 (tidak berkurang).
```

Program tetap berjalan dan kembali ke menu setelah setiap error.

</details>

---

## 🧱 Penerapan Konsep PBO

| Konsep | Penerapan | Lokasi |
|---|---|---|
| 🎭 **Abstraksi** | `PaymentGateway(ABC)` dengan `@abstractmethod process_payment()` | `models/base.py` |
| 🧬 **Pewarisan** | `CreditCardPayment` dan `EWalletPayment` memakai `super().__init__()` lalu meng-override `process_payment()` | `models/domain.py` |
| 🧩 **Composition** | `Order` membuat objek `OrderItem` sendiri di dalam `add_item()` | `models/domain.py` |
| 🔗 **Aggregation** | `Order` menerima `Customer`, `OrderItem` menerima `Product`, `OrderService` menerima `PaymentGateway` dari luar | `models/` |
| 🔒 **Enkapsulasi** | `__price` dan `__stock` bersifat private, diakses lewat getter dan setter yang menolak nilai negatif | `models/domain.py` |
| ⚙️ **Instance method** | `reduce_stock()`, `get_subtotal()`, `place_order()` | `models/` |
| 🏭 **Class method** | `Product.create_discounted_product()` dan `from_dict()` | `models/domain.py` |
| 🧮 **Static method** | `Product.calculate_tax()` | `models/domain.py` |
| 🚨 **Custom exception** | `StoreError` dengan empat turunan | `exceptions/` |
| 🧯 **try-except-else-finally** | Alur `OrderService.place_order()` | `models/services.py` |
| 💾 **Persistensi** | `save_data()` dan `load_data()` memakai `pathlib.Path` dan `json` | `storage/persistence.py` |
| 🏷️ **Type hints** | Seluruh method dan atribut | semua modul |

---

## 📐 Class Diagram

<div align="center">

![Class Diagram](docs/class_diagram.png)

</div>

<details>
<summary><b>Versi Mermaid (dirender langsung oleh GitHub)</b></summary>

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

</details>

---

## 🔄 Alur Pemrosesan Pesanan

```mermaid
flowchart LR
    A([Mulai]) --> B{Pesanan kosong<br/>atau stok kurang?}
    B -- ya --> X[/InvalidStockError<br/>InsufficientStockError/]
    B -- tidak --> C[Hitung total + PPN 11%]
    C --> D{Bayar lewat<br/>PaymentGateway}
    D -- gagal --> Y[/PaymentFailedError/]
    D -- berhasil --> E[Kurangi stok]
    E --> F[(Simpan ke JSON)]
    F --> G([Pesanan berhasil])
    X --> H([finally: proses selesai])
    Y --> H
    G --> H
```

Seluruh alur dibungkus `try-except-else-finally`: error ditangkap dan dijelaskan lewat pesan,
stok baru berkurang setelah pembayaran berhasil, dan blok `finally` selalu dijalankan.

---

## 🚨 Hierarki Exception

```text
Exception
└── StoreError
    ├── InvalidPriceError        harga negatif atau diskon di luar 0-100%
    ├── InvalidStockError        stok atau jumlah pesanan tidak valid
    ├── InsufficientStockError   stok tidak mencukupi
    └── PaymentFailedError       saldo atau limit tidak cukup
```

Karena semuanya turun dari `StoreError`, satu `except StoreError` sudah cukup untuk menangkap
seluruh error aplikasi, dan error yang spesifik tetap bisa ditangkap tersendiri.

---

## 🗂️ Struktur Proyek

```text
Capstone-Project-PBO/
├── 📁 models/
│   ├── base.py              # PaymentGateway (kelas abstrak)
│   ├── domain.py            # kelas konkret, composition, aggregation
│   └── services.py          # OrderService (alur bisnis)
├── 📁 exceptions/
│   └── custom_exceptions.py # hierarki custom exception
├── 📁 storage/
│   └── persistence.py       # simpan dan muat JSON
├── 📁 data/
│   └── app_data.json        # data tersimpan
├── 📁 docs/
│   └── class_diagram.png
└── 📄 main.py               # titik masuk, menu interaktif
```

---

## 👥 Tim Pengembang

| Anggota | Peran | Tanggung Jawab |
|---|---|---|
| **Anggota 1** | Pembayaran & Penyimpanan | `PaymentGateway`, `CreditCardPayment`, `EWalletPayment`, penyimpanan JSON |
| **Anggota 2** | Produk & Pelanggan | `Product`, `Customer`: enkapsulasi, classmethod, staticmethod |
| **Anggota 3** | Pesanan & Alur Bisnis | `OrderItem`, `Order`, `OrderService`: composition, aggregation, alur bisnis |
| **Anggota 4** (Ketua) | Eksepsi, Integrasi & Kualitas | custom exception, integrasi `domain.py`, `main.py`, pengujian, dokumentasi |

> ✏️ *Ganti "Anggota 1-4" dengan nama lengkap sebelum dikumpulkan.*

---

<div align="center">

Dibuat untuk Capstone Project PBO · Universitas Sam Ratulangi · 2026

</div>
