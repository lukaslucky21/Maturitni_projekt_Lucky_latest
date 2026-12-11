# Normalizace databáze ASTRO STRIKE (BCNF)

Tabulka je v BCNF, když na levé straně každé netriviální funkční závislosti je nadklíč.

| Tabulka | Klíče | Funkční závislosti | BCNF |
|---|---|---|---|
| `hraci` | `id_hrace`, `prezdivka`, `email` (všechny kandidátní) | `id_hrace → prezdivka, email, heslo_hash, datum_registrace`; `prezdivka → …`; `email → …` | ano – vlevo je vždy kandidátní klíč |
| `hry` | `id_hry` | `id_hry → id_hrace, skore, vlna, cas_s, zniceno, datum` | ano |
| `odznaky` | `id_odznaku`, `kod`, `nazev` | `id_odznaku → kod, nazev, popis`; `kod → …`; `nazev → …` | ano |
| `hraci_odznaky` | `(id_hrace, id_odznaku)` | `(id_hrace, id_odznaku) → datum_ziskani` | ano |

Rozhodnutí kvůli BCNF:

- V `hry` není přezdívka hráče, jen cizí klíč `id_hrace`. Kdyby tam byla, platilo by `id_hrace → prezdivka`, a `id_hrace` v `hry` není klíč.
- V `hraci_odznaky` není `id_hry`. Platilo by `id_hry → id_hrace` a `id_hry` by nebyl nadklíč, takže by tabulka nebyla v BCNF.
- Osobní rekord, počet her a součet sestřelených nepřátel se neukládají, počítají se dotazem (`MAX`, `COUNT`, `SUM`). Nevzniká tak redundance.

Vztahy:

- `hraci` 1 : N `hry`
- `hraci` M : N `odznaky` (přes `hraci_odznaky`)
