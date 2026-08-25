import time
import random
import threading
import requests
from concurrent.futures import ThreadPoolExecutor, as_completed
from rich.console import Console
from rich.progress import (Progress, SpinnerColumn, BarColumn, TextColumn,
                           MofNCompleteColumn, TimeElapsedColumn)
from config import (API_URL, STORE_CODE, SIZE, HEADERS, START_PAGE,
                    MAX_PAGES, DELAY_MIN, DELAY_MAX, TIMEOUT, MAX_RETRY, VARIANT_WORKERS)
from parser import parse_product, expand_variants, strip_internal_fields

console = Console()

def fetch_page(session, cid, page):
    params = {"page": page, "size": SIZE, "category_id": cid, "store_code": STORE_CODE}
    for attempt in range(1, MAX_RETRY + 1):
        try:
            r = session.get(API_URL, headers=HEADERS, params=params, timeout=TIMEOUT)
            if r.status_code == 200:
                return r.json()
            if r.status_code in (429, 503):
                time.sleep(4 * attempt)
                continue
            return None
        except requests.exceptions.RequestException:
            time.sleep(2 * attempt)
    return None

def fetch_detail(session, url_key):
    url = f"{API_URL}{url_key}"
    for attempt in range(1, MAX_RETRY + 1):
        try:
            r = session.get(url, headers=HEADERS, params={"store_code": STORE_CODE}, timeout=TIMEOUT)
            if r.status_code == 200:
                return r.json().get("data", {}).get("variants") or []
            if r.status_code in (429, 503):
                time.sleep(4 * attempt)
                continue
            return []
        except requests.exceptions.RequestException:
            time.sleep(2 * attempt)
    return []

def scrape_listing(session, cid, cat_name):
    rows = []
    first = fetch_page(session, cid, START_PAGE)
    if not first:
        return rows
    
    items = first.get("data", {}).get("items") or []
    total = first.get("data", {}).get("total_count")
    total = int(total) if total is not None else None

    if not items:
        console.print(f"  [yellow]No items found for {cat_name}.[/]")
        return rows

    cols = [
        TextColumn("  [cyan]{task.description}[/]"),
        BarColumn(bar_width=32, complete_style="green", finished_style="green"),
        TextColumn("[green]{task.percentage:>3.0f}%[/]") if total else SpinnerColumn(),
        MofNCompleteColumn(), TextColumn("items"), TimeElapsedColumn(),
    ]

    with Progress(*cols, console=console) as prog:
        task = prog.add_task(f"[1/2] Fetching {cat_name}", total=total)
        rows += [parse_product(i) for i in items]
        prog.update(task, advance=len(items))
        page = START_PAGE + 1

        while page < START_PAGE + MAX_PAGES:
            data = fetch_page(session, cid, page)
            if not data:
                break
            items = data.get("data", {}).get("items") or []
            if not items:
                break
            rows += [parse_product(i) for i in items]
            prog.update(task, advance=len(items))
            if total and len(rows) >= total:
                break
            page += 1
            time.sleep(random.uniform(DELAY_MIN, DELAY_MAX))

        if total is None:
            prog.update(task, total=len(rows), completed=len(rows))

    return rows

def fetch_all_variants(session, parent_rows):
    configurable = [r for r in parent_rows if r.get("_type_id") == "configurable"]
    simple       = [r for r in parent_rows if r.get("_type_id") != "configurable"]

    for r in simple:
        r["SKU_Varian"] = r["SKU_Induk"]

    if not configurable:
        strip_internal_fields(parent_rows)
        return parent_rows

    console.print(f"  [cyan][2/2] Resolving variants for {len(configurable)} configurable items...[/]")

    expanded = []
    lock = threading.Lock()

    cols = [
        TextColumn("  [blue]{task.description}[/]"),
        BarColumn(bar_width=32, complete_style="blue", finished_style="blue"),
        TextColumn("[blue]{task.percentage:>3.0f}%[/]"),
        MofNCompleteColumn(), TextColumn("items"), TimeElapsedColumn(),
    ]

    with Progress(*cols, console=console) as prog:
        task = prog.add_task("Variants", total=len(configurable))

        def _fetch(row):
            url_key = row.get("_url_key", "")
            variants = fetch_detail(session, url_key) if url_key else []
            time.sleep(random.uniform(0.1, 0.4))
            return expand_variants(row, variants)

        with ThreadPoolExecutor(max_workers=VARIANT_WORKERS) as pool:
            futures = {pool.submit(_fetch, r): r for r in configurable}
            for fut in as_completed(futures):
                result = fut.result()
                with lock:
                    expanded.extend(result)
                    prog.update(task, advance=1)

    all_rows = simple + expanded
    strip_internal_fields(all_rows)
    return all_rows