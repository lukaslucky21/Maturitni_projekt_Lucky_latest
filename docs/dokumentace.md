# Dokumentace – ASTRO STRIKE

Autor: Lukáš Lucký · třída EP4 · SPŠ a VOŠ Kladno · Projekt 4 · 2026

## 1. Účel

ASTRO STRIKE je jednoduchá vesmírná střílečka ve stylu Space Invaders propojená s webem a databází.
Hráč si na webu založí účet, ve hře se jím přihlásí a po každé hře se výsledek a získané odznaky uloží do databáze.
Web pak ukazuje žebříček, statistiky pilotů a profil hráče.

Projekt ukazuje propojení tří částí: **hra ↔ databáze ↔ web**.

## 2. Technologie

| Část | Technologie |
|------|-------------|
| hra | Python 3.14, pygame-ce 2.5 |
| grafika a zvuky | Kenney – Space Shooter Redux, licence CC0 |
| pozadí | Freepik – Realistické pozadí galaxie (magnific.com), licence Freepik s uvedením autora |
| font | Press Start 2P (Google Fonts), licence SIL OFL 1.1 |
| připojení hry k DB | mysql-connector-python, ruční SQL dotazy s parametry `%s` |
| web | Python 3 + Flask 3, šablony Jinja2, HTML 5, jeden soubor CSS 3 |
| připojení webu k DB | mysql-connector-python, ruční SQL dotazy s parametry `%s` |
| databáze | MySQL / MariaDB z XAMPP, InnoDB, utf8mb4 |
| hesla | `werkzeug.security`: `generate_password_hash()` (web) a `check_password_hash()` (web i hra) |
| testy | unittest (standardní knihovna Pythonu) |
| vývoj | VS Code, Git |

Nepoužívá se žádný herní engine, CSS framework ani ORM. Web je ve Flasku, který je v zadání povolený.

## 3. Struktura projektu

```
astro-strike/
├── game/            hra (Python + pygame-ce)
│   ├── main.py      start programu, přihlášení, menu, konec hry, žebříček
│   ├── hra.py       herní logika: hráč, nepřátelé, střely, vlny, skóre, odznaky
│   ├── database.py  SQL dotazy, ověření hesla, lokální záloha výsledků
│   ├── settings.py  všechna čísla a připojení k DB
│   └── assets/      obrázky a zvuky (CC0), font (OFL)
├── web/             web
│   ├── app.py       Flask aplikace: všechny routy, dotazy do DB, registrace, přihlášení, session
│   ├── pripojeni.py údaje pro připojení k DB
│   ├── templates/   šablony Jinja2: base.html a stránky, které z ní dědí ({% extends %})
│   └── static/      css/style.css, img/ (screenshoty a diagramy)
├── database/        schema.sql (CREATE + INSERT), queries.sql, normalizace.md
├── docs/            dokumentace, manuál, prezentace, přehled, diagramy
├── nastroje/        spuštění MySQL a webu z XAMPP, nahrání databáze
├── tests/           automatické testy
├── .vscode/         spouštění ve VS Code (Run and Debug)
└── requirements.txt
```

Podrobnější popis kódu je v [prehled.md](prehled.md).

## 4. Databáze

Čtyři tabulky v BCNF:

- `hraci` – účty (přezdívka a e-mail jsou UNIQUE)
- `hry` – výsledky her, **1 : N** k `hraci`
- `odznaky` – seznam odznaků
- `hraci_odznaky` – vazební tabulka **M : N** mezi hráči a odznaky

ER diagram: [er_diagram.md](er_diagram.md), ověření BCNF: [../database/normalizace.md](../database/normalizace.md),
ukázkové dotazy SELECT / UPDATE / DELETE: [../database/queries.sql](../database/queries.sql).

## 5. Spuštění

```powershell
python -m venv venv
venv\Scripts\activate
python -m pip install -r requirements.txt
python nastroje/nahrat_databazi.py
python nastroje/spustit_web.py
```

V druhém terminálu s aktivovaným `venv`: `cd game` a `python main.py`. Testy: `python -m unittest discover tests -v`.
Podrobný postup a popis ovládání je v [manual.md](manual.md).

## 6. Závislosti

| Závislost | Proč |
|-----------|------|
| Python 3 | hra, testy, pomocné skripty |
| pygame-ce | okno, vykreslování, vstupy, zvuk |
| mysql-connector-python | spojení hry s MySQL |
| Flask (+ werkzeug) | webový server a hashování hesel |
| XAMPP (MySQL) | databáze |

Knihovny Pythonu jsou v `requirements.txt` a instalují se do virtuálního prostředí `venv`.

## 7. Testy

`tests/test_hra.py` obsahuje 35 testů v modulu `unittest`. Každá testovací třída dědí z `unittest.TestCase`
a testuje jednu funkci nebo třídu, každá metoda `test_...` ověřuje jednu konkrétní věc.

| Třída | Co testuje | Použité asserty |
|-------|-----------|-----------------|
| `TestOverHeslo` | ověření hesla z webu: správné, špatné, prázdné, poškozený a chybějící hash | `assertTrue`, `assertFalse` |
| `TestHesloZWebu` | heslo uložené webem jde ve hře ověřit, velká písmena, heslo není v hashi čitelné, pokaždé jiný hash | `assertTrue`, `assertFalse`, `assertNotIn`, `assertNotEqual` |
| `TestVyhodnotOdznaky` | odznaky a jejich hranice (vlna 2/3, 49/50 sestřelů, 1999/2000 bodů), neúplný výsledek | `assertEqual`, `assertIn`, `assertNotIn`, `assertRaises` |
| `TestStrela` | pohyb střely a její smazání za okrajem obrazovky | `assertAlmostEqual`, `assertEqual` |
| `TestHra` | stav hry: začátek, body, životy, konec hry, okraje obrazovky, pohyb formace, další vlna | `assertEqual`, `assertTrue`, `assertNotIn`, `assertGreater` |

Testy běží bez okna a bez zvuku (`SDL_VIDEODRIVER=dummy`), takže je jde spustit kdekoli.
Spuštění: `python -m unittest discover tests -v` nebo `python tests/test_hra.py`.

## 8. Omezení

- Web i hra počítají s MySQL na `localhost` s uživatelem `root` bez hesla (výchozí XAMPP). Jiné údaje se musí změnit ve dvou souborech.
- Pomocné skripty v `nastroje/` hledají XAMPP jen ve složkách `xampp…` na discích C:, D: a E: a fungují jen na Windows.
- Hra má pevné okno 800 × 600 px, nemá pauzu a nejde hrát po síti.
- Výsledky hosta a výsledky uložené při výpadku databáze zůstávají jen v `game/lokalni_skore.json` a do databáze se později nepřenesou.
- Hra je záměrně jednoduchá: jeden druh střelby, žádné power-upy ani bossové.
