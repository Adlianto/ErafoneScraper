# config.py

API_URL          = "https://jeanne.eraspace.com/products/api/v4.1/products/"
STORE_CODE       = "erafone"
SIZE             = 50
PRODUCT_URL_BASE = "https://eraspace.com/erafone/"

CATEGORIES = {
    "Smartphone": 7422,
    "Tablet": 7424,
    "Laptop": 7425,
    "Audio": 7418,
    "Wearable": 7417,
    "Accessorie": 7414,
    "Camera": 7419,
    "Electronic": 7420,
}

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/120.0 Safari/537.36",
    "Accept": "application/json",
    "X-Platform": "web",
    "Referer": "https://eraspace.com/",
    "Origin": "https://eraspace.com",
}

START_PAGE      = 1
MAX_PAGES       = 300
DELAY_MIN       = 0.8
DELAY_MAX       = 1.8
TIMEOUT         = 20
MAX_RETRY       = 3
VARIANT_WORKERS = 6

BRANDS = {
    "Apple":         ["iphone","ipad","macbook","imac","airpods","apple watch","apple","mac "],
    "Samsung":       ["samsung","galaxy"],
    "Xiaomi":        ["xiaomi","redmi","poco","mi "],
    "OPPO":          ["oppo"],
    "vivo":          ["vivo"],
    "realme":        ["realme"],
    "Infinix":       ["infinix"],
    "Tecno":         ["tecno"],
    "iQOO":          ["iqoo"],
    "Honor":         ["honor"],
    "Huawei":        ["huawei"],
    "Sharp":         ["sharp","aquos"],
    "Nokia":         ["nokia"],
    "itel":          ["itel"],
    "Advan":         ["advan"],
    "Nothing":       ["nothing","cmf"],
    "Google":        ["google","pixel"],
    "Motorola":      ["motorola","moto "],
    "ZTE":           ["zte","nubia"],
    "TCL":           ["tcl"],
    "LG":            ["lg "],
    "ASUS":          ["asus","rog","zenfone"],
    "Lenovo":        ["lenovo","legion","thinkpad","ideapad"],
    "Acer":          ["acer","predator"],
    "Dell":          ["dell"],
    "MSI":           ["msi"],
    "HP":            ["hp "],
    "Sony":          ["sony"],
    "JBL":           ["jbl"],
    "Bose":          ["bose"],
    "Beats":         ["beats"],
    "Marshall":      ["marshall"],
    "Harman Kardon": ["harman"],
    "Shokz":         ["shokz"],
    "QCY":           ["qcy"],
    "Anker":         ["anker","soundcore"],
    "Philips":       ["philips","phillips"],
    "Garmin":        ["garmin"],
    "Amazfit":       ["amazfit"],
    "GoPro":         ["gopro"],
    "DJI":           ["dji"],
    "Insta360":      ["insta360"],
}

GENERIC = {"anti","tempered","premium","case","cover","charger","kabel","cable","for","new","ori"}