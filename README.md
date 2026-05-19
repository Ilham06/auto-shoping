# AI Grocery Agent - Astronauts.id

Agen AI yang secara otomatis berbelanja di [Astronauts.id](https://astronauts.id) menggunakan `browser-use` dan GPT-4o-mini.

## Cara Kerja

Agent menggunakan library `browser-use` yang menggabungkan AI (GPT-4o-mini via LangChain) dengan Playwright untuk mengotomasi browser. Agent akan:

1. Membuka browser dan navigasi ke Astronauts.id
2. Mencari setiap produk dari daftar belanja satu per satu
3. Memilih produk paling relevan (atau alternatif jika tidak tersedia)
4. Menambahkan produk ke keranjang
5. Menampilkan ringkasan cart beserta total harga — **tanpa checkout otomatis**

## Instalasi

### 1. Clone atau masuk ke direktori project

```bash
cd ai-grocery-agent
```

### 2. Buat virtual environment (opsional tapi direkomendasikan)

```bash
python -m venv venv
source venv/bin/activate  # macOS/Linux
# atau
venv\Scripts\activate     # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Install browser Chromium untuk Playwright

```bash
playwright install chromium
```

## Setup Environment

### 1. Salin file `.env.example` menjadi `.env`

```bash
cp .env.example .env
```

### 2. Edit file `.env` dan isi dengan API key OpenAI kamu

```
OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

Dapatkan API key di: https://platform.openai.com/api-keys

## Menjalankan Agent

```bash
python main.py
```

Browser akan terbuka secara otomatis dan agent akan mulai berbelanja.

## Kustomisasi Daftar Belanja

Edit file `shopping_list.py` untuk mengubah produk yang akan dibeli:

```python
SHOPPING_LIST = [
    "susu ultra coklat",
    "kopi kapal api",
    "indomie goreng",
    "aqua 1.5L",
    "roti tawar",
    # tambahkan produk lain di sini
]
```

## Catatan Penting

- Agent **tidak akan melakukan checkout** secara otomatis
- Jika produk tidak ditemukan, agent akan mencoba alternatif yang mirip
- Pastikan koneksi internet stabil selama agent berjalan
- Proses bisa memakan waktu beberapa menit tergantung jumlah produk
