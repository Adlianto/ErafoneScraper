# main.py
import sys
import time
import requests
import questionary
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from config import CATEGORIES
from scraper import scrape_listing, fetch_all_variants
from parser import strip_internal_fields
from storage import make_df, save_exports

console = Console()

def show_menu():
    console.print()
    console.print(Panel.fit(
        "Erafone Scraper",
        border_style="cyan"
    ))

    choices = list(CATEGORIES.keys()) + ["All Categories"]
    
    selected_name = questionary.select(
        message=" ",
        choices=choices,
        use_indicator=True,
        instruction=" ",
        qmark=""
    ).ask()

    if not selected_name:
        return None, False

    # Selalu ambil detail varian secara otomatis tanpa nanya lagi
    fetch_v = True

    if selected_name == "All Categories":
        targets = [(cid, name) for name, cid in CATEGORIES.items()]
    else:
        targets = [(CATEGORIES[selected_name], selected_name)]

    return targets, fetch_v

def run_scraper(session):
    targets, fetch_variants = show_menu()
    if not targets:
        return False

    results = {}
    start = time.time()

    for cid, name in targets:
        console.print()
        parent_rows = scrape_listing(session, cid, name)
        if not parent_rows:
            continue

        if fetch_variants:
            rows = fetch_all_variants(session, parent_rows)
        else:
            strip_internal_fields(parent_rows)
            for r in parent_rows:
                r["SKU_Varian"] = r["SKU_Induk"]
            rows = parent_rows

        if rows:
            results[name] = make_df(rows)

    if not results:
        console.print("[red]No records fetched.[/]")
        return True

    saved_files = save_exports(results)
    dur = round(time.time() - start)

    s = Table(title="Scraping Summary", title_style="bold green")
    s.add_column("Category", style="cyan")
    s.add_column("Items", justify="right")
    for n, df in results.items():
        s.add_row(n, str(len(df)))
    s.add_row("[bold]Total[/]", f"[bold]{sum(len(d) for d in results.values())}[/]")
    
    console.print()
    console.print(s)
    console.print(f"\n[bold green]✓ Completed in {dur}s[/]")
    console.print("[dim]Output files:[/]")
    for f in saved_files:
        console.print(f"  • {f}")

    return True

def main():
    session = requests.Session()
    
    while True:
        status = run_scraper(session)
        if not status:
            break

        console.print()
        again = questionary.confirm(
            "Do you want to scrape another category?",
            default=False
        ).ask()

        if not again:
            console.print("\n exit \n")
            break

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        console.print("\n[yellow]Aborted by user.[/]\n")