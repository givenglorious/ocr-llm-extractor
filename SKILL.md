---
name: ocr-llm-extractor
description: Extract structured, categorized data (store, date, items, prices, quantities, categories) from receipt or invoice PDFs, JPGs, and PNGs using Tesseract OCR / PyMuPDF and Groq LLM (openai/gpt-oss-20b), validated with Pydantic and exported to Excel (.xlsx).
---

# OCR + LLM Extractor

Turn receipt photos and PDFs into structured, categorized Excel spreadsheets.

## When to use

Use this skill when the user wants to:
- Extract structured line items from one or more receipt/invoice files (`.pdf`, `.jpg`, `.jpeg`, `.png`).
- Batch-process a folder of receipts into a single categorized `.xlsx` file.
- Validate extracted receipt data against the `FoodShop` / `FoodItem` Pydantic schema.

## Prerequisites

- **Python 3.9+** with packages from `requirements.txt`:
  ```bash
  pip install -r requirements.txt
  ```
- **Tesseract OCR** installed on the system (required for image files; native PDF text uses PyMuPDF).
  - On Windows, the loader automatically falls back to `C:\Program Files\Tesseract-OCR\tesseract.exe` if `tesseract` is not on `PATH`.
- **Groq API key** set as environment variable `GROQ_API_KEY` (or inside a local `.env` file). Never print, log, or commit the key.

## Project files

- `loader.py` — `DataLoader(path).file_format()` extracts text from PDFs (PyMuPDF) or images (Tesseract OCR).
- `schemas.py` — Pydantic models `FoodShop` and `FoodItem`.
- `pipeline.py` — `extract_food_shop(text)` calls Groq `openai/gpt-oss-20b` (`max_completion_tokens=2048`) with forced tool calling and returns a validated `FoodShop`.
- `main.py` — `process_receipt_file(file_path)` runs OCR + LLM extraction for a single file.
- `batch.py` — `process_loader(folder_path)` processes all supported files in a folder and skips/logs failed ones.
- `excel.py` — `file_to_excel(results, output_path="hasil_ekstraksi.xlsx")` exports results to Excel via `openpyxl`.
- `batch_main.py` — End-to-end batch script reading `data/` and writing `hasil_ekstraksi.xlsx`.

## How to run

### 1. Single receipt
```python
from main import process_receipt_file, print_food_shop_data

data = process_receipt_file("path/to/receipt.jpg")
print_food_shop_data(data)
```

### 2. Batch folder to Excel
```python
from batch import process_loader
from excel import file_to_excel

results = process_loader("path/to/receipts_folder")
file_to_excel(results, "hasil_ekstraksi.xlsx")
```

Or run the default batch script (reads `data/`):
```bash
python batch_main.py
```

## Output schema

Each extracted receipt returns a `FoodShop` object containing:
- `nama_toko` (`str | None`), `nama_pelanggan` (`str | None`), `deskripsi` (`str | None`), `no_telepon` (`str | None`)
- `tanggal` (`date`, `YYYY-MM-DD`), `jam` (`str | None`), `biaya_admin` (`int | None`)
- `daftar_menu` (`list[FoodItem]`): `name` (`str`), `price` (`int`), `quantity` (`int`), `kategori` (`str`)

The exported Excel file contains columns: `toko`, `tanggal`, `nama_barang`, `harga_satuan`, `jumlah`, `subtotal`, `kategori`.

## Rules & error handling

- Validate that `GROQ_API_KEY` is configured before calling `extract_food_shop()`.
- Supported extensions are `.pdf`, `.jpg`, `.jpeg`, `.png`. Other formats raise `ValueError`.
- If the LLM returns no tool call, `extract_food_shop()` raises `ValueError` instead of failing silently.
- In batch mode, individual file failures are printed as `NO <filename>: <reason>` and processing continues.
- Do not bundle `.env` files, API keys, or private receipt images when sharing outputs.
