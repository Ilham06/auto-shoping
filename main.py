import asyncio
import os
from pathlib import Path

import httpx
from dotenv import load_dotenv
from browser_use import Agent, BrowserProfile, BrowserSession
from browser_use.llm.openai.chat import ChatOpenAI
from browser_use.llm.google.chat import ChatGoogle
from browser_use.llm.groq.chat import ChatGroq

from shopping_list import SHOPPING_LIST

load_dotenv()

PROFILE_DIR = Path.home() / ".browser_use" / "astro_profile"
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "gemini")


def get_llm():
    if LLM_PROVIDER == "gemini":
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY tidak ditemukan di .env")
        return ChatGoogle(model="gemini-2.5-flash", api_key=api_key)

    if LLM_PROVIDER == "groq":
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise ValueError("GROQ_API_KEY tidak ditemukan di .env")
        return ChatGroq(model="meta-llama/llama-4-scout-17b-16e-instruct", api_key=api_key)

    if LLM_PROVIDER == "ollama":
        model = os.getenv("OLLAMA_MODEL", "gemma3:4b")
        base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1")
        return ChatOpenAI(
            model=model,
            api_key="ollama",
            base_url=base_url,
        )

    if LLM_PROVIDER == "openrouter":
        api_key = os.getenv("OPENROUTER_API_KEY")
        if not api_key:
            raise ValueError("OPENROUTER_API_KEY tidak ditemukan di .env")
        model = os.getenv("OPENROUTER_MODEL", "google/gemini-2.0-flash-001")
        return ChatOpenAI(
            model=model,
            api_key=api_key,
            base_url="https://openrouter.ai/api/v1",
        )

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("OPENAI_API_KEY tidak ditemukan di .env")
    return ChatOpenAI(model="gpt-4o-mini", api_key=api_key)


async def send_telegram(message: str):
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID")
    if not token or not chat_id:
        print("⚠️  TELEGRAM_BOT_TOKEN atau TELEGRAM_CHAT_ID tidak ada di .env — skip notifikasi.")
        return
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    async with httpx.AsyncClient() as client:
        resp = await client.post(url, json={"chat_id": chat_id, "text": message, "parse_mode": "HTML"})
        if resp.status_code == 200:
            print("✅ Notifikasi Telegram terkirim.")
        else:
            print(f"⚠️  Gagal kirim Telegram: {resp.text}")


def build_task(shopping_list: list[str]) -> str:
    items = "\n".join(f"- {item}" for item in shopping_list)
    return f"""
Kamu adalah agen belanja otomatis di Astronauts.id. Lakukan langkah-langkah berikut:

LANGKAH 1 - BELANJA:
Untuk setiap produk berikut, lakukan secara berurutan:
   {items}

   Untuk setiap produk:
   a. Klik search/pencarian di website
   b. Ketik nama produk dan tekan Enter
   c. Pilih produk yang PALING RELEVAN dari hasil pencarian
   d. Jika produk tidak tersedia (stok habis), pilih alternatif yang paling mirip
   e. Tambahkan produk ke keranjang (klik tombol "Tambah" atau "Add to Cart")
   f. Lanjut ke produk berikutnya
   g. Setelah semua produk masuk cart, buka keranjang di bottomnav dan lanjut ke proses checkout
   h. Pilih metode pembayaran BCA Virtual Account
   i. Catat nomor Virtual Account(JANGAN klik bayar/konfirmasi pembayaran)

LANGKAH 2 - RINGKASAN:
Setelah selesai, tampilkan ringkasan dalam format PERSIS seperti ini (wajib ada semua baris):

=== RINGKASAN BELANJA ===
- [nama produk] x[jumlah] = Rp[harga]
- [nama produk] x[jumlah] = Rp[harga]
TOTAL: Rp[total]
VA BCA: [nomor virtual account]
TIDAK DITEMUKAN: [nama produk yang tidak ditemukan, atau "tidak ada"]

"""


def parse_summary(result: str) -> str:
    lines = result.splitlines()
    summary_lines = []
    inside = False
    for line in lines:
        if "RINGKASAN BELANJA" in line:
            inside = True
        if inside:
            summary_lines.append(line)
    return "\n".join(summary_lines) if summary_lines else result[-1500:]


async def main():
    llm = get_llm()

    PROFILE_DIR.mkdir(parents=True, exist_ok=True)
    is_first_run = not any(PROFILE_DIR.iterdir())

    profile = BrowserProfile(user_data_dir=PROFILE_DIR, headless=False)
    browser_session = BrowserSession(browser_profile=profile)

    task = build_task(SHOPPING_LIST)
    agent = Agent(task=task, llm=llm, browser_session=browser_session)

    print("=== AI Grocery Agent - Astronauts.id ===")
    print(f"Provider : {LLM_PROVIDER.upper()}")
    print(f"Daftar belanja ({len(SHOPPING_LIST)} item):")
    for item in SHOPPING_LIST:
        print(f"  - {item}")

    if is_first_run:
        print("\n[PERTAMA KALI] Browser akan terbuka — silakan LOGIN dulu ke Astronauts.id secara manual.")
        print("Setelah login, agent akan otomatis melanjutkan belanja.\n")
    else:
        print("\nSession ditemukan — agent langsung belanja.\n")

    result = await agent.run()

    print("\n=== AGENT SELESAI ===")
    print(result)

    summary = parse_summary(str(result))

    # Ekstrak nomor VA dari ringkasan jika ada
    va_line = next((l for l in summary.splitlines() if "VA BCA:" in l), None)
    va_info = f"\n\n💳 <b>{va_line.strip()}</b>" if va_line else ""

    telegram_msg = (
        f"🛒 <b>Belanja Astronauts.id Selesai!</b>"
        f"{va_info}\n\n"
        f"<pre>{summary}</pre>"
    )
    await send_telegram(telegram_msg)


if __name__ == "__main__":
    asyncio.run(main())
