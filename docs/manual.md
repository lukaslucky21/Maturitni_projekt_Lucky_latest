# Uživatelský manuál – ASTRO STRIKE

ASTRO STRIKE je vesmírná střílečka ve stylu Space Invaders. Účet si založíš na webu, ve hře se jím přihlásíš a výsledky pak uvidíš na webu.

## 1. Co je potřeba

- Windows s nainstalovaným **Pythonem 3** (projekt je odzkoušený na 3.14)
- **XAMPP** (stačí MySQL), složka `xampp…` na disku C:, D: nebo E:
- webový prohlížeč

## 2. Spuštění

### Instalace (jen poprvé)

V terminálu ve složce projektu:

```powershell
python -m venv venv
venv\Scripts\activate
python -m pip install -r requirements.txt
```

Když Windows napíše, že `python` nenašel, použij místo prvního řádku `py -m venv venv`.
Na macOS / Linuxu se prostředí aktivuje příkazem `source venv/bin/activate`.

Hra používá **pygame-ce** (komunitní verze Pygame), v kódu se importuje jako `import pygame`. Klasický `pygame` nemá balíček pro Python 3.14.

### Databáze (jen poprvé)

```powershell
python nastroje/nahrat_databazi.py
```

Skript spustí MySQL z XAMPP a nahraje `database/schema.sql`. Databázi `astro_strike` vždy smaže a vytvoří znovu se vzorovými daty.
Jde to i ručně: v phpMyAdmin otevři záložku SQL, vlož celý `schema.sql` a klikni na Provést.

Když má MySQL heslo, nastav ho v `game/settings.py` (`PASSWORD`) a `web/pripojeni.py` (`PASSWORD`).

### Web

```powershell
python nastroje/spustit_web.py
```

Spustí MySQL a Flask web a otevře <http://localhost:5000>. Web běží, dokud skript nezastavíš (Ctrl+C).

### Hra

V novém terminálu (znovu `venv\Scripts\activate`):

```powershell
cd game
python main.py
```

### Ve VS Code

Otevři ve VS Code složku `astro-strike` (File → Open Folder), vlevo klikni na **Run and Debug** (Ctrl+Shift+D), nahoře vyber konfiguraci a klikni na zelenou šipku. Konfigurace **Web + hra** spustí obojí najednou.

Vzorové účty: `Lukas`, `Orion`, `Nova`, heslo u všech `heslo123`.

## 3. Web

| Stránka | Co na ní je |
|---------|-------------|
| O hře | popis hry, screenshoty, jak začít |
| Pravidla | pravidla, ovládání, body, odznaky |
| Výsledky | nejlepší hry s hledáním pilota a filtrem podle vlny, statistiky pilotů, odznaky |
| Databáze | ER diagram a popis tabulek |
| Diagramy | tři vývojové diagramy herních mechanik |
| Autor | informace o autorovi a technologiích |
| Registrace | založení účtu (přezdívka 3–30 znaků, e-mail, heslo aspoň 6 znaků) |
| Přihlášení | přihlášení přezdívkou a heslem |
| Profil | statistiky, odehrané hry a odznaky přihlášeného hráče |

**Příklad:** na stránce Výsledky napiš do pole *Hledat pilota* `or` a vyber *Aspoň vlna 3*. Zobrazí se jen hry pilotů, kteří mají v přezdívce „or“ (např. Orion) a došli aspoň do 3. vlny.

## 4. Hra

### Přihlášení

![Přihlášení](../web/static/img/prihlaseni.png)

Po spuštění se hra zeptá na přezdívku a heslo (stejné jako na webu).
**Tab** přepne pole, **Enter** přihlásí, **Esc** přeskočí přihlášení a hraje se jako **host**.
Výsledek hosta se uloží jen do `game/lokalni_skore.json`.

**Příklad:** napiš přezdívku `Lukas`, stiskni Tab, napiš heslo `heslo123` a stiskni Enter. Objeví se menu a dole je napsáno „Pilot: Lukas“.

### Menu

![Menu](../web/static/img/menu.png)

Šipkami nahoru a dolů vybereš položku, Enterem ji potvrdíš.

- **HRÁT** – spustí hru.
- **ŽEBŘÍČEK** – 10 nejlepších her z databáze.
- **ZMĚNIT HRÁČE** – vrátí na přihlášení.
- **KONEC** – zavře hru.

Dole je vidět přihlášený pilot a stav databáze (`DB: online` / `DB: offline`).

### Hraní

![Hraní](../web/static/img/hra.png)

| Akce | Klávesa |
|------|---------|
| pohyb | šipky vlevo / vpravo nebo A / D |
| střelba (držet) | mezerník |
| zpět do menu (hra se neuloží) | Esc |

- Máš 3 životy (vpravo nahoře), každý zásah ti jeden ubere.
- Formace jde do strany, u okraje se otočí, klesne a zrychlí.
- Za sestřelení dostaneš 10–30 bodů podle řady. Po zničení celé formace přiletí další, rychlejší vlna.
- Hra končí, když přijdeš o všechny životy, nebo když formace doletí až k tobě.

### Konec hry

![Konec hry](../web/static/img/konec.png)

Zobrazí se skóre, vlna, počet sestřelů a nově získané odznaky. U přihlášeného hráče se výsledek uloží do databáze a hned je vidět na webu.
Enter vrátí do menu.

## 5. Chybové stavy

| Situace | Co se stane |
|---------|-------------|
| MySQL neběží | přihlášení vypíše „Databáze není dostupná.“, dá se hrát jako host (Esc), žebříček ukáže „Databáze neběží.“ |
| databáze spadne během hry | výsledek se uloží do `lokalni_skore.json`, hra ukáže „Výsledek uložen jen lokálně.“ |
| přihlášení bez vyplnění | „Vyplň přezdívku i heslo.“ |
| špatná přezdívka nebo heslo | hra i web: „Špatná přezdívka nebo heslo.“ |
| registrace s obsazenou přezdívkou nebo e-mailem | „Přezdívka nebo e-mail už je zaregistrovaný.“ |
| neplatný e-mail, krátké heslo, hesla se neshodují | web vypíše chybu u registrace a nic neuloží |
| web bez databáze | stránky Výsledky a Profil vypíšou „Databáze neběží. Spusť MySQL v XAMPP.“ |
| profil bez přihlášení | přesměruje na přihlášení |
| `No module named 'pygame'` | není aktivované `venv`: spusť `venv\Scripts\activate` a `python -m pip install -r requirements.txt` |
| chybí obrázek nebo zvuk v `game/assets` | hra místo obrázku nakreslí obdélník, zvuk vynechá |
| `XAMPP nebyl nalezen` | XAMPP musí být ve složce `xampp…` na disku C:, D: nebo E: |
