import csv
from datetime import datetime
from pathlib import Path
import requests

BASE_DIR = Path(__file__).parent
INPUT_FILE = BASE_DIR / "strony.txt"
OUTPUT_FILE = BASE_DIR / "raport.csv"


def sprawdz_strone(url: str) -> dict:
    teraz = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    if(url.startswith("https://")):
        https = "TAK"
    else:
        https = "NIE"
    try:
        odpowiedz = requests.get(url, timeout=5)
        czas_ms = round(odpowiedz.elapsed.total_seconds() * 1000)
        status = str(odpowiedz.status_code)
        uwagi = "OK" if odpowiedz.ok else "Błąd HTTP"
    except requests.exceptions.RequestException as blad:
        czas_ms = 0
        status = "BŁĄD"
        uwagi = type(blad).__name__

    return {
        "data": teraz,
        "url": url,
        "status": status,
        "czas_ms": czas_ms,
        "uwagi": uwagi,
        "https": https,
    }


def main():
    if not INPUT_FILE.exists():
        print(f"Nie znaleziono pliku: {INPUT_FILE}")
        return

    adresy = [
        linia.strip()
        for linia in INPUT_FILE.read_text(encoding="utf-8").splitlines()
        if linia.strip()
    ]

    wyniki = []
    for url in adresy:
        wynik = sprawdz_strone(url)
        wyniki.append(wynik)
        print(f"[{wynik['status']}] {wynik['url']} ({wynik['https']}) ({wynik['czas_ms']} ms) - {wynik['uwagi']}")

    with OUTPUT_FILE.open("w", newline="", encoding="utf-8") as plik:
        kolumny = ["data", "url", "status", "czas_ms", "uwagi", "https"]
        writer = csv.DictWriter(plik, fieldnames=kolumny)
        writer.writeheader()
        writer.writerows(wyniki)

    print(f"\nZapisano raport w: {OUTPUT_FILE.name}")


if __name__ == "__main__":
    main()