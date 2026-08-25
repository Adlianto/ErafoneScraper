# storage.py
import os
import json
import re
import datetime
import pandas as pd

DATA_DIR = "data"
WEB_DIR = os.path.join(DATA_DIR, "web")
EXPORTS_DIR = os.path.join(DATA_DIR, "exports")

def ensure_dirs():
    os.makedirs(WEB_DIR, exist_ok=True)
    os.makedirs(EXPORTS_DIR, exist_ok=True)

def slugify(text):
    return re.sub(r'[^a-z0-9]+', '_', text.lower()).strip('_')

def update_master_json(new_rows):
    """Menggabungkan data baru ke data master JSON tanpa duplikasi (berdasarkan SKU)."""
    ensure_dirs()
    master_path = os.path.join(WEB_DIR, "products.json")
    
    existing_data = {}
    if os.path.exists(master_path):
        try:
            with open(master_path, "r", encoding="utf-8") as f:
                loaded = json.load(f)
                for item in loaded:
                    key = item.get("SKU_Varian") or item.get("SKU_Induk")
                    if key:
                        existing_data[key] = item
        except Exception:
            existing_data = {}

    # Update atau insert data baru
    for item in new_rows:
        key = item.get("SKU_Varian") or item.get("SKU_Induk")
        if key:
            existing_data[key] = item  # Timpa dengan harga & stok paling baru

    # Simpan kembali seluruh data gabungan
    master_list = list(existing_data.values())
    with open(master_path, "w", encoding="utf-8") as f:
        json.dump(master_list, f, indent=2, ensure_ascii=False)
    
    return master_path, len(master_list)

def make_df(rows):
    df = pd.DataFrame(rows)
    if "Nama" in df.columns:
        df = df.dropna(subset=["Nama"])
    has_varian = "SKU_Varian" in df.columns and df["SKU_Varian"].str.len().gt(0).any()
    key = "SKU_Varian" if has_varian else "SKU_Induk"
    return df.drop_duplicates(subset=[key]).reset_index(drop=True)

def save_exports(results):
    ensure_dirs()
    today = datetime.date.today().isoformat()
    saved = []

    # Kumpulkan semua rows untuk update master JSON
    all_rows = []
    for name, df in results.items():
        all_rows.extend(df.to_dict(orient="records"))

    json_path, total_master = update_master_json(all_rows)
    saved.append(f"{json_path} ({total_master} total unique items in database)")

    # Simpan Excel & CSV ke sub-folder masing-masing kategori
    for name, df in results.items():
        cat_folder = os.path.join(EXPORTS_DIR, slugify(name))
        os.makedirs(cat_folder, exist_ok=True)

        slug = slugify(name)
        xlsx = os.path.join(cat_folder, f"{slug}_{today}.xlsx")
        csv  = os.path.join(cat_folder, f"{slug}_{today}.csv")

        df.to_excel(xlsx, index=False)
        df.to_csv(csv, index=False, encoding="utf-8-sig")
        saved.extend([xlsx, csv])

    return saved