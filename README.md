# ASTRO STRIKE

Jednoduchá vesmírná střílečka ve stylu Space Invaders. Python 3 + Pygame (pygame-ce), web ve Flasku (Python), databáze MySQL (XAMPP).
Hráč se přihlašuje účtem z webu, po konci hry se skóre a odznaky uloží do databáze a jsou vidět na webu.

## Struktura

```
astro-strike/
├── game/
│   ├── main.py        hlavní smyčka, přihlášení, menu, konec hry, žebříček
│   ├── hra.py         herní logika: hráč, nepřátelé, střely, vlny, skóre, odznaky
│   ├── database.py    SQL dotazy přes mysql-connector-python, ověření hesla, lokální záloha
│   ├── settings.py    všechna čísla a připojení k databázi
│   └── assets/        obrázky a zvuky (Kenney, CC0), pozadí (Freepik), font (Press Start 2P, OFL)
├── web/               webová stránka ve Flasku
│   ├── app.py         routy: o hře, pravidla, výsledky, databáze, diagramy, autor, registrace, přihlášení, profil
│   ├── pripojeni.py   údaje pro připojení k databázi
│   ├── templates/     šablony Jinja2 (base.html + stránky přes {% extends %})
│   └── static/        css/style.css, img/ (screenshoty a diagramy)
├── database/
│   ├── schema.sql     CREATE TABLE + vzorová data (INSERT)
│   ├── queries.sql    SELECT (JOIN, WHERE, ORDER BY, GROUP BY, LIKE), UPDATE, DELETE
│   └── normalizace.md ověření BCNF
├── docs/              dokumentace, manual, prezentace, prehled, ER diagram, datové toky, vývojové diagramy
├── nastroje/          spuštění MySQL a webu z XAMPP, nahrání databáze
├── tests/test_hra.py  automatické testy (unittest)
├── .vscode/          spouštění ve VS Code (Run and Debug)
└── requirements.txt   knihovny pro venv
```

## Instalace

Ve složce projektu (prostředí se vytváří jen poprvé, aktivace je potřeba v každém novém terminálu):

```powershell
python -m venv venv
venv\Scripts\activate              # Windows
# source venv/bin/activate         # macOS / Linux
python -m pip install -r requirements.txt
```

Když Windows hlásí, že `python` nenašel, vytvoř prostředí přes `py -m venv venv`.
Instaluje se **pygame-ce** (v kódu `import pygame`), klasický `pygame` nemá balíček pro Python 3.14.

## Spuštění

S aktivovaným `venv`:

```powershell
python nastroje/nahrat_databazi.py   # jen poprvé (smaže a vytvoří databázi astro_strike)
python nastroje/spustit_web.py       # MySQL + web na http://localhost:5000
cd game
python main.py                       # hra
```

Ve VS Code: otevři složku `astro-strike` (File → Open Folder), v **Run and Debug** (Ctrl+Shift+D) vyber konfiguraci (např. **Web + hra**) a klikni na zelenou šipku.

Vzorové účty: `Lukas`, `Orion`, `Nova`, heslo u všech `heslo123`. Nový účet si založíš na webu na stránce Registrace.
Když MySQL neběží, hra nespadne: hraje se jako host a výsledek se uloží do `game/lokalni_skore.json`.
Připojení k DB se mění v `game/settings.py` a `web/pripojeni.py`.

## Ovládání a pravidla

| Akce | Klávesa |
|---|---|
| pohyb | šipky vlevo / vpravo nebo A / D |
| střelba (držet) | mezerník |
| zpět do menu | Esc |
| menu | šipky nahoru / dolů, Enter |
| přihlášení | Tab = další pole, Enter = přihlásit, Esc = hrát jako host |

- Máš 3 životy, každý zásah nepřátelskou střelou ti jeden ubere.
- Formace nepřátel jde do strany, u okraje se otočí, klesne a zrychlí.
- Po sestřelení celé formace přiletí další, rychlejší vlna.
- Hra končí, když přijdeš o všechny životy, nebo když formace doletí k tobě.
- Body: horní řada 30, prostřední řady 20, spodní řada 10.
- Odznaky: První krev, Přeživší (3. vlna), Lovec (50 sestřelů), Eso (2000 bodů), Veterán (5 minut).

## Databáze

4 tabulky v BCNF: `hraci` 1:N `hry`, `hraci` M:N `odznaky` přes `hraci_odznaky`.
Hra po přihlášení ověří heslo (`SELECT`), v menu ukáže žebříček (`JOIN`, `ORDER BY`)
a po konci hry uloží výsledek (`INSERT INTO hry`) a nové odznaky (`INSERT IGNORE INTO hraci_odznaky`).
Hesla jsou uložená jen jako hash: web je vytváří funkcí `generate_password_hash()` a web i hra je ověřují funkcí `check_password_hash()` z knihovny `werkzeug.security` (instaluje se s Flaskem).

## Testy

`python -m unittest discover tests -v` nebo `python tests/test_hra.py` (s aktivovaným `venv`).
35 testů v modulu `unittest`: každá třída testuje jednu funkci nebo třídu, každá metoda `test_...` ověřuje jednu věc.
Testuje se heslo, odznaky (i hranice jako 49/50 sestřelů), střely, body, životy, okraje obrazovky, pohyb formace a další vlna.

## Grafika a zvuky

Obrázky a zvuky jsou z balíčku **Space Shooter Redux** od Kenney (<https://kenney.nl>), licence CC0 (volné použití). Licence je v `game/assets/LICENCE-kenney.txt`.
Pozadí **Realistické pozadí galaxie** je od Freepik (<https://www.magnific.com/cz/vektory-zdarma/realisticke-pozadi-galaxie_14351302.htm>), bezplatná licence s uvedením autora, viz `game/assets/LICENCE-pozadi.txt`.
Font **Press Start 2P** (CodeMan38, <https://fonts.google.com/specimen/Press+Start+2P>) má licenci SIL Open Font License 1.1, je v `game/assets/LICENCE-press-start-2p.txt`.
Když font chybí, hra použije Consolas.
Když některý obrázek chybí, hra místo něj nakreslí obdélník a nespadne.
