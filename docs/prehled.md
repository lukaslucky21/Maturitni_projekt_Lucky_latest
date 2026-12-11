# Přehled pro vývojáře – ASTRO STRIKE

## 1. Struktura kódu

### Hra (`game/`)

| Soubor | Hlavní třídy a funkce | Zodpovědnost |
|--------|----------------------|--------------|
| `main.py` | `Aplikace` | hlavní smyčka, stavy obrazovek (`prihlaseni`, `menu`, `hra`, `konec`, `zebricek`), uložení výsledku |
| `hra.py` | `Hra`, `Objekt`, `Strela`, `Nepritel`, `vyhodnot_odznaky()` | jedna hra: pohyb, střelba, kolize, vlny, skóre |
| `database.py` | `Databaze`, `over_heslo()`, `uloz_lokalne()` | SQL dotazy, ověření hesla, lokální záloha |
| `settings.py` | konstanty | rozměry, rychlosti, barvy, připojení k DB |

Herní smyčka v `Aplikace.spust()` běží na 60 FPS: **události → update → vykreslení**.
Pohyb se násobí časem snímku `dt`, takže hra běží stejně rychle i při jiném FPS.

### Web (`web/`)

- `app.py` – Flask aplikace. Každá stránka je jedna funkce s `@app.route`.
  - `pripoj()` vytvoří spojení s MySQL, `dotaz()` provede SELECT a vrátí řádky, nebo `None`, když databáze neběží.
  - `registrace()`, `prihlaseni()`, `odhlaseni()` – účty a `session`, heslo přes `generate_password_hash()` / `check_password_hash()`.
  - `vysledky()`, `profil()` – čtení z databáze. Profil bez přihlášení přesměruje na přihlášení.
- `pripojeni.py` – konstanty `HOST`, `USER`, `PASSWORD`, `DATABASE`.
- `templates/base.html` – společná hlavička, navigace a patička. Ostatní šablony z ní dědí (`{% extends "base.html" %}`).
- `static/` – CSS a obrázky, v šablonách přes `url_for('static', ...)`.

### Databáze (`database/`)

- `schema.sql` – vytvoření databáze, tabulek a vzorová data
- `queries.sql` – ukázkové dotazy (JOIN, WHERE, ORDER BY, GROUP BY, LIKE, UPDATE, DELETE)
- `normalizace.md` – ověření BCNF

## 2. Datové toky

| Co | Odkud | Kam |
|----|-------|-----|
| nový účet | formulář na stránce `/registrace` | `INSERT INTO hraci` |
| přihlášení | web / menu hry | `SELECT … FROM hraci` + ověření hashe |
| výsledek hry | `Aplikace.dokonci_hru()` → `Databaze.uloz_hru()` | `INSERT INTO hry`, `INSERT INTO hraci_odznaky` (jedna transakce) |
| žebříček | `hry` ⋈ `hraci` | obrazovky hry |
| výsledky, profil | `hry`, `hraci`, `odznaky`, `hraci_odznaky` | stránky `/vysledky`, `/profil` |
| výsledek bez DB | herní smyčka | `game/lokalni_skore.json` |

Vývojové diagramy jsou v [vyvojove_diagramy.md](vyvojove_diagramy.md).

## 3. Technologie

Python 3 + pygame-ce, mysql-connector-python, Flask + Jinja2 + werkzeug, MySQL / MariaDB (XAMPP), HTML 5 + CSS 3, unittest, Git.
Všechny SQL dotazy jsou psané ručně a používají parametry, takže jsou chráněné proti SQL injection.

## 4. Jak začít s vývojem

1. Připrav prostředí a databázi podle [manual.md](manual.md).
2. Otevři složku `astro-strike` ve VS Code, interpret `venv` se vybere sám (nastavení je v `.vscode/`).
3. Spusť testy: `python -m unittest discover tests -v`.
4. Čísla jako rychlosti, životy nebo body měň v `game/settings.py`, ne přímo v kódu.

Příklady úprav:

- **jiný vzhled nepřátel** – dej nový PNG do `game/assets` a změň název v `Hra.__init__` v `hra.py`.
- **nový odznak** – přidej řádek do `INSERT INTO odznaky` v `schema.sql` a podmínku do `vyhodnot_odznaky()` a název do `ODZNAKY` v `hra.py`, k tomu test do `tests/test_hra.py`.
- **nová stránka webu** – přidej funkci s `@app.route` do `app.py`, šablonu do `templates/` (začne `{% extends "base.html" %}`) a odkaz do navigace v `base.html`.
- **vlastní grafika** – přepiš PNG ve `game/assets` souborem se stejným názvem, velikost se upraví sama.

## 5. Rizika

| Riziko | Dopad | Jak je řešené |
|--------|-------|---------------|
| MySQL neběží | hra ani web nemohou číst a zapisovat | hra hraje offline a ukládá lokálně, web vypíše chybu místo pádu |
| web a hra by ověřovaly heslo jinak | hráč z webu se nepřihlásí ve hře | oba používají `werkzeug.security`, hlídají to testy |
| SQL injection | únik nebo smazání dat | jen připravené dotazy s parametry |
| XSS na webu | cizí skript ve stránce | šablony Jinja2 samy escapují vypisovaný text |
| tajný klíč session v gitu | někdo by mohl podvrhnout přihlášení | klíč se bere z proměnné prostředí `SECRET_KEY`, jinak se vytvoří náhodný |
| jiná verze Pythonu ve škole | `pygame` nejde nainstalovat | používá se pygame-ce, které má balíčky pro nové verze |
| `nahrat_databazi.py` smaže databázi | ztráta odehraných her | spouštět jen při první instalaci |
