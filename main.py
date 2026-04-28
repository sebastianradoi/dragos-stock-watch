from pathlib import Path
import sys

import yfinance as yf


COMPANIES_FILE: Path = Path(__file__).parent / "companies.txt"
DEFAULT_THRESHOLD_PERCENT: float = 10.0
DEFAULT_PERIOD: str = "1mo"


def load_tickers(file_path: Path) -> list[str]:
    if not file_path.exists():
        print(f"Lipseste {file_path}. Creeaza fisierul cu un ticker per linie.")
        sys.exit(1)

    lines: list[str] = file_path.read_text(encoding="utf-8").splitlines()
    tickers: list[str] = []
    for raw in lines:
        ticker: str = raw.strip().upper()
        if ticker and not ticker.startswith("#"):
            tickers.append(ticker)
    return tickers


def fetch_drops(tickers: list[str], threshold_percent: float, period: str) -> list[dict]:
    drops: list[dict] = []
    for ticker in tickers:
        stock: yf.Ticker = yf.Ticker(ticker)
        hist = stock.history(period=period)

        if len(hist) < 2:
            print(f"  [skip] {ticker}: date insuficiente")
            continue

        start_price: float = float(hist["Close"].iloc[0])
        end_price: float = float(hist["Close"].iloc[-1])
        change_percent: float = ((end_price - start_price) / start_price) * 100

        company_name: str = stock.info.get("longName", ticker) if hasattr(stock, "info") else ticker

        if change_percent <= -threshold_percent:
            drops.append({
                "ticker": ticker,
                "company_name": company_name,
                "start_price": round(start_price, 2),
                "end_price": round(end_price, 2),
                "change_percent": round(change_percent, 2),
            })
            print(f"  [DROP] {ticker} ({company_name}): {change_percent:.2f}%")
        else:
            print(f"  [ok]   {ticker}: {change_percent:.2f}%")

    drops.sort(key=lambda d: d["change_percent"])
    return drops


def build_claude_prompt(drops: list[dict], threshold_percent: float, period: str) -> str:
    if not drops:
        return (
            f"Nicio companie din lista mea nu a scazut cu mai mult de {threshold_percent}% "
            f"in ultima perioada ({period}). Totul stabil."
        )

    lines: list[str] = [
        f"Salut Claude! Am verificat o lista de companii si am gasit {len(drops)} care au scazut "
        f"cu mai mult de {threshold_percent}% in ultima perioada ({period}).",
        "",
        "Date brute (sortate de la cea mai mare scadere la cea mai mica):",
        "",
        "```json",
    ]

    import json

    lines.append(json.dumps(drops, indent=2, ensure_ascii=False))
    lines.append("```")
    lines.append("")
    lines.append(
        "Te rog formateaza-mi un raport clar in romana cu:"
    )
    lines.append("- tabel cu ticker, nume companie, pret start, pret end, scadere %")
    lines.append("- sortat de la cea mai mare scadere")
    lines.append("- la final un rand cu media scaderii si un comentariu scurt")

    return "\n".join(lines)


def main() -> None:
    print("=" * 70)
    print(f"Verific companiile din {COMPANIES_FILE.name} pentru scaderi >{DEFAULT_THRESHOLD_PERCENT}% in ultima {DEFAULT_PERIOD}...")
    print("=" * 70)

    tickers: list[str] = load_tickers(COMPANIES_FILE)
    print(f"Am incarcat {len(tickers)} tickere.\n")

    drops: list[dict] = fetch_drops(tickers, DEFAULT_THRESHOLD_PERCENT, DEFAULT_PERIOD)

    print()
    print("=" * 70)
    print("COPIAZA TOT TEXTUL DE MAI JOS SI PUNE-L IN CHAT-UL CLAUDE")
    print("=" * 70)
    print()
    print(build_claude_prompt(drops, DEFAULT_THRESHOLD_PERCENT, DEFAULT_PERIOD))
    print()
    print("=" * 70)
    print("STOP - aici se termina mesajul pentru Claude")
    print("=" * 70)


if __name__ == "__main__":
    main()
