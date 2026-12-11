# Vývojové diagramy

## Herní smyčka

Každý snímek hra načte klávesy, posune loď, střely a nepřátele, vyhodnotí zásahy a vykreslí obrazovku.

![Herní smyčka](../web/static/img/diagram_smycka.svg)

## Pohyb formace nepřátel

Formace jde do strany. U okraje se otočí, zrychlí a klesne. Když doletí k hráči, hra končí.

![Pohyb formace nepřátel](../web/static/img/diagram_formace.svg)

## Uložení výsledku

Přihlášenému hráči se hra uloží do databáze. Hostovi nebo při výpadku databáze se uloží jen do souboru.

![Uložení výsledku](../web/static/img/diagram_ulozeni.svg)
