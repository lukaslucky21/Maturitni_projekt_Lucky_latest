# ER diagram – databáze `astro_strike`

![ER diagram](../web/static/img/er_diagram.svg)

Chenova notace: obdélník = entita, elipsa = atribut (podtržený = primární klíč),
kosočtverec = vztah, u čar kardinalita **1 / N / M**.
DDL: [`../database/schema.sql`](../database/schema.sql).

## Tabulky

| Tabulka | Popis | Kdo zapisuje | Kdo čte |
|---------|-------|--------------|---------|
| `hraci` | účty hráčů (přezdívka, e-mail, hash hesla) | web (registrace) | web, hra (přihlášení) |
| `hry` | jeden řádek = jedna dohraná hra | hra | web (výsledky, profil), hra (žebříček) |
| `odznaky` | seznam odznaků | SQL skript | web, hra |
| `hraci_odznaky` | vazební tabulka M:N – kdo co získal a kdy | hra | web, hra |

## Vztahy

| Vztah | Typ | Realizace |
|-------|-----|-----------|
| HRÁČI – *odehrál* – HRY | 1 : N | `hry.id_hrace` → `hraci.id_hrace` |
| ODZNAKY – *získal* – HRÁČI | M : N | `hraci_odznaky` se složeným klíčem `(id_hrace, id_odznaku)`, atribut vztahu `datum_ziskani` |

Cizí klíče mají `ON DELETE CASCADE ON UPDATE CASCADE`. Ověření BCNF je v [`../database/normalizace.md`](../database/normalizace.md).
