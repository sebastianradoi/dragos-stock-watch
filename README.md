# dragos-stock-watch

Script simplu care verifică o listă de companii și raportează care au scăzut peste un anumit prag procentual în ultima lună. Datele sunt luate gratis prin Yahoo Finance, iar formatarea raportului final se face în chat-ul Claude (claude.ai sau Claude Code) — fără API key, fără tokeni plătiți.

## Cum funcționează

1. Citește lista de tickere din `companies.txt`
2. Pentru fiecare ticker, descarcă istoricul prețurilor pe ultima lună prin `yfinance`
3. Calculează procentul de scădere între prima și ultima zi din interval
4. Filtrează companiile care au scăzut cu mai mult de 10% (configurabil)
5. Generează un mesaj formatat, gata de pus în chat-ul Claude pentru raportul final

## Instalare

```bash
git clone git@github.com:sebastianradoi/dragos-stock-watch.git
cd dragos-stock-watch

python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Utilizare

### 1. Editează lista de companii

Deschide `companies.txt` și pune câte un ticker pe linie. Liniile care încep cu `#` sunt ignorate (poți să-ți pui comentarii).

```
AAPL
MSFT
TSLA
# Companii din retail
NKE
DIS
```

### 2. Rulează scriptul

```bash
python main.py
```

Output-ul arată cam așa:

```
======================================================================
Verific companiile din companies.txt pentru scaderi >10.0% in ultima 1mo...
======================================================================
Am incarcat 20 tickere.

  [ok]   AAPL: 8.51%
  [ok]   MSFT: 18.35%
  [DROP] NKE (NIKE, Inc.): -11.90%
  [ok]   KO: -1.09%
  ...

======================================================================
COPIAZA TOT TEXTUL DE MAI JOS SI PUNE-L IN CHAT-UL CLAUDE
======================================================================

Salut Claude! Am verificat o lista de companii si am gasit 1 care au scazut...

[mesaj formatat cu datele și un prompt pentru raport]

======================================================================
STOP - aici se termina mesajul pentru Claude
======================================================================
```

### 3. Trimite raportul către Claude

Copiază tot textul dintre `COPIAZA TOT TEXTUL...` și `STOP` și pune-l în chat-ul Claude (web la [claude.ai](https://claude.ai) sau în Claude Code). Claude îți va genera un raport formatat frumos, cu tabel și concluzii.

## Configurare

În `main.py` poți modifica:

| Variabilă | Default | Descriere |
|---|---|---|
| `DEFAULT_THRESHOLD_PERCENT` | `10.0` | Pragul de scădere (în %) peste care un ticker apare în raport |
| `DEFAULT_PERIOD` | `"1mo"` | Perioada de analiză (`1d`, `5d`, `1mo`, `3mo`, `6mo`, `1y`, `2y`, `5y`, `10y`, `ytd`, `max`) |

## De ce nu folosește direct API-ul Anthropic?

Pentru că nu trebuie. Task-ul de fetch + filtrare e 100% determinist și se face local. Singurul lucru pentru care are sens un LLM este formatarea raportului final, iar asta o face Claude gratis în chat — fără API key, fără tokeni plătiți, fără setup suplimentar.

## Cerințe

- Python 3.10+
- `yfinance >= 0.2.40`

## Limitări cunoscute

- Yahoo Finance poate avea ocazional date incomplete sau lipsă pentru tickere mai exotice
- Dacă un ticker e invalid sau nu există date suficiente, scriptul îl skipează cu un warning
- Prețurile sunt cele de închidere ale primei și ultimei zile din interval — nu high/low
