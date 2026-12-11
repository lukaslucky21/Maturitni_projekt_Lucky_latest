# Nastaveni hry - vsechna cisla mam tady, at je nemusim hledat v kodu
import os

SIRKA = 800
VYSKA = 600
FPS = 60

# slozky a soubory
SLOZKA = os.path.dirname(os.path.abspath(__file__))
SLOZKA_ASSETU = os.path.join(SLOZKA, "assets")
SOUBOR_LOKALNI = os.path.join(SLOZKA, "lokalni_skore.json")

# pripojeni k databazi (XAMPP: uzivatel root bez hesla)
HOST = "localhost"          # adresa databazoveho serveru
USER = "root"               # uzivatelske jmeno
PASSWORD = ""               # heslo (XAMPP ho nema)
DATABASE = "astro_strike"   # nazev databaze

# barvy
BILA = (240, 240, 255)
SEDA = (130, 140, 160)
ZLUTA = (255, 220, 60)
ZELENA = (80, 230, 120)
CERVENA = (255, 90, 90)
POZADI = (10, 12, 30)

# hrac
ZIVOTY = 3
RYCHLOST_HRACE = 400        # px za sekundu
RYCHLOST_STRELY = 600       # px za sekundu
NABITI_ZBRANE = 0.4         # s mezi dvema vystrely

# nepratele
RADKY = 4
SLOUPCE = 8
BODY = [30, 20, 20, 10]     # body za nepritele v kazdem radku (horni radek nejvic)
RYCHLOST_FORMACE = 50       # px za sekundu v 1. vlne
ZRYCHLENI_ZA_VLNU = 15      # o kolik je kazda dalsi vlna rychlejsi
KROK_DOLU = 20              # o kolik formace klesne u okraje
STRELBA_NEPRATEL = 1.0      # s mezi vystrely nepratel v 1. vlne
RYCHLOST_STRELY_NEPRATEL = 300
