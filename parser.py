import re
from config import BRANDS, GENERIC, PRODUCT_URL_BASE

def detect_brand(nama):
    n = str(nama).lower().strip()
    for b, al in BRANDS.items():
        for a in al:
            if n.startswith(a):
                return b
    fw = re.split(r'[\s\-/]', str(nama).strip())[0]
    return "LAINNYA" if (not fw or fw.lower() in GENERIC) else fw

def parse_product(item):
    name  = item.get("name")
    price = item.get("price")
    promo = item.get("special_price")
    diskon = ""
    try:
        if price and promo and promo < price:
            diskon = f"{round((price - promo) / price * 100)}%"
    except TypeError:
        pass

    aset = item.get("attribute_set_name", "") or ""
    tipe = aset.split("/")[-1].strip() if "/" in aset else aset
    img  = item.get("thumbnail")
    if not img:
        mg = item.get("media_galleries") or []
        if mg and isinstance(mg, list):
            img = mg[0].get("file")

    url_key  = item.get("url_key", "")
    sku      = item.get("sku", "")
    in_stock = item.get("quantity_and_stock_status", 0)

    return {
        "Nama":        name,
        "Brand":       detect_brand(name),
        "Tipe_Produk": tipe,
        "SKU_Induk":   sku,
        "SKU_Varian":  "",
        "Kapasitas":   "",
        "Warna":       "",
        "Varian":      "",
        "Harga":       price,
        "Harga_Promo": promo,
        "Diskon":      diskon,
        "Stok_Qty":    item.get("qty"),
        "Status_Stok": "Ready" if in_stock == 1 else "Habis",
        "Link_Gambar": img,
        "Link_Produk": (PRODUCT_URL_BASE + url_key) if url_key else "",
        "_url_key":    url_key,
        "_type_id":    item.get("type_id", ""),
    }

def expand_variants(base, variants):
    active = [v for v in variants if v.get("is_active", True)]
    if not active:
        base["SKU_Varian"] = base["SKU_Induk"]
        return [base]

    rows = []
    for v in active:
        attrs = {a["attribute_label"]: a["option_label"] for a in v.get("attribute", [])}
        row = dict(base)
        row["SKU_Varian"]  = v.get("sku") or base["SKU_Induk"]
        row["Varian"]      = v.get("options_label", "")
        row["Kapasitas"]   = attrs.get("Kapasitas", "")
        row["Warna"]       = attrs.get("Warna", "")
        row["Stok_Qty"]    = v.get("qty")
        row["Status_Stok"] = "Ready" if v.get("stock_status") == 1 else "Habis"
        rows.append(row)
    return rows

def strip_internal_fields(rows):
    for r in rows:
        r.pop("_url_key", None)
        r.pop("_type_id", None)