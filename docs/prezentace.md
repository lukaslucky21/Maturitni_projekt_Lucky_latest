# Prezentace – ASTRO STRIKE

Lukáš Lucký · třída EP4 · SPŠ a VOŠ Kladno · Projekt 4 · 2026

---

## 1. Problém

- Klasické arkádové hry si pamatují nejlepší skóre jen na jednom počítači.
- Hráč nemá kde porovnat výsledky s ostatními ani sledovat svůj postup.
- Cíl projektu: propojit **hru, web a databázi** do jednoho funkčního celku.

---

## 2. Řešení

**ASTRO STRIKE** – jednoduchá vesmírná střílečka ve stylu Space Invaders.

- **Web** – registrace a přihlášení, pravidla, žebříček, profil hráče, diagramy.
- **Hra** – přihlášení stejným účtem jako na webu, po hře uloží skóre a odznaky.
- **Databáze MySQL** – jeden společný zdroj dat pro hru i web.

---

## 3. Cílová skupina

- hráči, kteří mají rádi krátké arkádové hry na pár minut
- hráči, které baví soutěžit v žebříčku a sbírat odznaky
- spolužáci a učitelé jako ukázka propojení Pythonu (hra i web ve Flasku) a SQL

---

## 4. Přínos

- Výsledky se neztratí a jsou vidět na webu hned po dohrání.
- Motivace hrát znovu: žebříček a 5 odznaků.
- Hra funguje i bez databáze – výsledek se uloží lokálně a hra nespadne.
- Bezpečnost: hesla jen jako hash (`werkzeug.security`), všechny dotazy s parametry.
- Krátký a čitelný kód (4 soubory), komentovaný a pokrytý 35 automatickými testy.

---

## 5. Ukázka – hra

![Menu](../web/static/img/menu.png)

![Hraní](../web/static/img/hra.png)

- formace nepřátel, která zrychluje a klesá
- 3 životy, vlny jsou čím dál rychlejší
- grafika a zvuky Kenney (CC0), pozadí Freepik, retro font Press Start 2P (OFL)

---

## 6. Ukázka – web a databáze

- Stránka **Výsledky**: hledání pilota (`LIKE`), filtr podle vlny (`WHERE`), řazení (`ORDER BY`), statistiky (`GROUP BY`).
- Stránka **Profil**: moje hry a odznaky (`LEFT JOIN` přes vazební tabulku M:N).

![ER diagram](../web/static/img/er_diagram.svg)

Tabulky `hraci` 1:N `hry` a `hraci` M:N `odznaky` přes `hraci_odznaky`, normalizováno do BCNF.

---

## 7. Možnosti rozvoje

- nahrání lokálně uložených výsledků do databáze, až znovu poběží
- power-upy, boss, výběr obtížnosti, pauza
- ovládání gamepadem, nastavení hlasitosti
- týdenní žebříček a hledání podle data na webu
- multiplayer pro dva hráče u jednoho počítače
- přenos hry do prohlížeče (pygbag)

---

## Děkuji za pozornost

Dotazy?
