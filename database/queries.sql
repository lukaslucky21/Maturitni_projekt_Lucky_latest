-- =====================================================================
-- ASTRO STRIKE - ukazkove dotazy (SELECT, UPDATE, DELETE)
-- Spoustet az po schema.sql
-- =====================================================================
SET NAMES utf8mb4;
USE astro_strike;

-- ---------- SELECT ----------

-- 1) TOP 10 zebricek (JOIN + ORDER BY) - stejny dotaz pouziva hra
SELECT h.prezdivka, g.skore, g.vlna, g.cas_s, g.datum
FROM hry g
JOIN hraci h ON h.id_hrace = g.id_hrace
ORDER BY g.skore DESC, g.cas_s ASC
LIMIT 10;

-- 2) hry jednoho hrace (WHERE)
SELECT id_hry, skore, vlna, cas_s, datum
FROM hry
WHERE id_hrace = 1
ORDER BY datum DESC;

-- 3) statistiky hracu (GROUP BY + SUM/COUNT/MAX)
SELECT h.prezdivka,
       COUNT(g.id_hry)  AS pocet_her,
       SUM(g.zniceno)   AS sestreleno_celkem,
       MAX(g.skore)     AS rekord,
       MAX(g.vlna)      AS nejvyssi_vlna,
       SUM(g.cas_s)     AS cas_celkem_s
FROM hraci h
LEFT JOIN hry g ON g.id_hrace = h.id_hrace
GROUP BY h.id_hrace, h.prezdivka
ORDER BY rekord DESC;

-- 4) vyhledani hrace podle casti prezdivky (LIKE)
SELECT id_hrace, prezdivka, datum_registrace
FROM hraci
WHERE prezdivka LIKE '%o%';

-- 5) odznaky hrace pres vazebni tabulku M:N (2x JOIN)
SELECT h.prezdivka, o.nazev, o.popis, ho.datum_ziskani
FROM hraci_odznaky ho
JOIN hraci h   ON h.id_hrace = ho.id_hrace
JOIN odznaky o ON o.id_odznaku = ho.id_odznaku
WHERE h.prezdivka = 'Lukas'
ORDER BY ho.datum_ziskani;

-- 6) odznaky, ktere ma aspon jeden hrac, a kolik hracu je ma (GROUP BY + HAVING)
SELECT o.nazev, COUNT(ho.id_hrace) AS pocet_hracu
FROM odznaky o
LEFT JOIN hraci_odznaky ho ON ho.id_odznaku = o.id_odznaku
GROUP BY o.id_odznaku, o.nazev
HAVING COUNT(ho.id_hrace) >= 1
ORDER BY pocet_hracu DESC;

-- 7) hry s vysokym skore za posledni mesic (WHERE s vice podminkami)
SELECT h.prezdivka, g.skore, g.datum
FROM hry g
JOIN hraci h ON h.id_hrace = g.id_hrace
WHERE g.skore >= 1000
  AND g.datum >= NOW() - INTERVAL 30 DAY
ORDER BY g.skore DESC;

-- ---------- UPDATE ----------

-- zmena e-mailu hrace
UPDATE hraci SET email = 'nova.pilot@example.cz' WHERE prezdivka = 'Nova';

-- oprava popisu odznaku
UPDATE odznaky SET popis = 'Sestřel úplně prvního nepřítele.' WHERE kod = 'prvni_krev';

-- ---------- DELETE ----------

-- smazani jedne hry (napr. testovaci zaznam)
DELETE FROM hry WHERE id_hry = 4;

-- odebrani odznaku hraci
DELETE FROM hraci_odznaky WHERE id_hrace = 3 AND id_odznaku = 1;

-- smazani hrace - diky ON DELETE CASCADE zmizi i jeho hry a odznaky
-- DELETE FROM hraci WHERE prezdivka = 'Nova';
