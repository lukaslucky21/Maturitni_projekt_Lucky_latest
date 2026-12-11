-- =====================================================================
-- ASTRO STRIKE - databaze (MySQL / MariaDB, XAMPP)
-- 4 tabulky: hraci, hry (1:N), odznaky, hraci_odznaky (M:N)
-- Spusteni: v phpMyAdmin zalozka SQL -> vlozit cely soubor -> Proved
-- =====================================================================

SET NAMES utf8mb4;

DROP DATABASE IF EXISTS astro_strike;
CREATE DATABASE astro_strike CHARACTER SET utf8mb4 COLLATE utf8mb4_czech_ci;
USE astro_strike;

-- hraci registrovani na webu
-- heslo ukladam jen jako hash (generate_password_hash z werkzeug)
CREATE TABLE hraci (
    id_hrace         INT UNSIGNED NOT NULL AUTO_INCREMENT,
    prezdivka        VARCHAR(30)  NOT NULL UNIQUE,
    email            VARCHAR(100) NOT NULL UNIQUE,
    heslo_hash       VARCHAR(255) NOT NULL,
    datum_registrace DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id_hrace)
) ENGINE=InnoDB;

-- kazda odehrana hra (jeden hrac ma vice her -> 1:N)
CREATE TABLE hry (
    id_hry     INT UNSIGNED     NOT NULL AUTO_INCREMENT,
    id_hrace   INT UNSIGNED     NOT NULL,
    skore      INT UNSIGNED     NOT NULL DEFAULT 0,
    vlna       SMALLINT UNSIGNED NOT NULL DEFAULT 1,
    cas_s      INT UNSIGNED     NOT NULL DEFAULT 0,
    zniceno    INT UNSIGNED     NOT NULL DEFAULT 0,
    datum      DATETIME         NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id_hry),
    CONSTRAINT fk_hry_hrac FOREIGN KEY (id_hrace) REFERENCES hraci (id_hrace)
        ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB;

-- seznam vsech odznaku (achievementu)
CREATE TABLE odznaky (
    id_odznaku INT UNSIGNED NOT NULL AUTO_INCREMENT,
    kod        VARCHAR(30)  NOT NULL UNIQUE,
    nazev      VARCHAR(50)  NOT NULL UNIQUE,
    popis      VARCHAR(255) NOT NULL,
    PRIMARY KEY (id_odznaku)
) ENGINE=InnoDB;

-- vazebni tabulka M:N (hrac muze mit vic odznaku, odznak muze mit vic hracu)
CREATE TABLE hraci_odznaky (
    id_hrace      INT UNSIGNED NOT NULL,
    id_odznaku    INT UNSIGNED NOT NULL,
    datum_ziskani DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id_hrace, id_odznaku),
    CONSTRAINT fk_ho_hrac FOREIGN KEY (id_hrace) REFERENCES hraci (id_hrace)
        ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_ho_odznak FOREIGN KEY (id_odznaku) REFERENCES odznaky (id_odznaku)
        ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB;

-- =====================================================================
-- Vzorova data (heslo vsech tri hracu je: heslo123)
-- =====================================================================

INSERT INTO hraci (prezdivka, email, heslo_hash) VALUES
('Lukas', 'lukas@example.cz', 'scrypt:32768:8:1$e7aLedtcoGrCRWS1$53433bfd00bebeaca07d40fb614223b0cf2e686faa6a692733701fb19dba3842c7d0de16a1206190caa3cae43975f4ddca4346cdca7b05708a90339f82457f45'),
('Orion', 'orion@example.cz', 'scrypt:32768:8:1$YMzdNUdKwuTFEN3n$ac1d177c8d212066e80d31f585b4625774168d9a957e8787fad1ee621118806182de4e029093f393cac74bfb57377a6249193c57dfb5a076a7d60a6673ac1ff0'),
('Nova',  'nova@example.cz',  'scrypt:32768:8:1$OUThHVq57KCDSqga$c6841bacdee821c0b80d86ba6d43491d7818883d3ec761a85aa651b356ba6d524c109380e389b7860e959290c75546e9cba7f3cc5e08ca1a6a13eb8d50ed23ba');

INSERT INTO odznaky (kod, nazev, popis) VALUES
('prvni_krev', 'První krev', 'Sestřel svého prvního nepřítele.'),
('vlna_3',     'Přeživší',   'Dojdi do 3. vlny.'),
('lovec',      'Lovec',      'Sestřel 50 nepřátel v jedné hře.'),
('eso',        'Eso',        'Získej 2000 bodů v jedné hře.'),
('veteran',    'Veterán',    'Vydrž ve hře 5 minut.');

INSERT INTO hry (id_hrace, skore, vlna, cas_s, zniceno, datum) VALUES
(1, 2450, 4, 412, 98, '2026-11-20 18:12:00'),
(1,  830, 2, 151, 40, '2026-11-21 19:40:00'),
(2, 1880, 3, 333, 75, '2026-11-22 16:05:00'),
(2,  320, 1,  64, 16, '2026-11-23 20:30:00'),
(3, 1270, 3, 240, 55, '2026-11-24 17:55:00');

INSERT INTO hraci_odznaky (id_hrace, id_odznaku, datum_ziskani) VALUES
(1, 1, '2026-11-20 18:00:00'),
(1, 2, '2026-11-20 18:05:00'),
(1, 3, '2026-11-20 18:10:00'),
(1, 4, '2026-11-20 18:12:00'),
(1, 5, '2026-11-20 18:12:00'),
(2, 1, '2026-11-22 15:58:00'),
(2, 2, '2026-11-22 16:01:00'),
(2, 3, '2026-11-22 16:05:00'),
(3, 1, '2026-11-24 17:50:00'),
(3, 2, '2026-11-24 17:52:00'),
(3, 3, '2026-11-24 17:55:00');
