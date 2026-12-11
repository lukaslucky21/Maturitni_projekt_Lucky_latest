# Testy hry ASTRO STRIKE (unittest)
# spoustim z hlavni slozky:  python -m unittest discover tests -v
# nebo primo:               python tests/test_hra.py
import os
import sys
import unittest

# testy poustim bez okna a bez zvuku, aby sly spustit kdekoli
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "game"))

import pygame
from werkzeug.security import generate_password_hash

from database import over_heslo
from hra import Hra, Strela, vyhodnot_odznaky
from settings import SIRKA, VYSKA, ZIVOTY

# pygame potrebuje kvuli obrazkum okno, tak vytvorim neviditelne 1x1
pygame.init()
pygame.display.set_mode((1, 1))

# hash hesla "heslo123" hrace Lukas ze schema.sql (vytvoril ho web funkci generate_password_hash)
HASH_LUKAS = ("scrypt:32768:8:1$e7aLedtcoGrCRWS1$53433bfd00bebeaca07d40fb614223b0cf2e686faa6a692733701fb19dba"
              "3842c7d0de16a1206190caa3cae43975f4ddca4346cdca7b05708a90339f82457f45")


def vysledek(skore=0, vlna=1, zniceno=0, cas_s=0):
    """Pomocna funkce: slovnik s vysledkem hry jako z Hra.vysledek()."""
    return {"skore": skore, "vlna": vlna, "zniceno": zniceno, "cas_s": cas_s}


class KlavesyTest(dict):
    """Nahrada za pygame.key.get_pressed(): stisknute jsou jen klavesy ze slovniku."""

    def __getitem__(self, klavesa):
        """Vrati True jen pro klavesy, ktere jsou ve slovniku."""
        return self.get(klavesa, False)


class TestOverHeslo(unittest.TestCase):
    """Funkce over_heslo() - heslo z webu musi jit overit ve hre."""

    def test_spravne_heslo(self):
        """Spravne heslo ze vzorovych dat projde."""
        self.assertTrue(over_heslo("heslo123", HASH_LUKAS))

    def test_spatne_heslo(self):
        """Heslo lisici se jednim znakem neprojde."""
        self.assertFalse(over_heslo("heslo124", HASH_LUKAS))

    def test_prazdne_heslo(self):
        """Prazdne heslo neprojde."""
        self.assertFalse(over_heslo("", HASH_LUKAS))

    def test_poskozeny_hash(self):
        """Nesmysl misto hashe nespadne, jen vrati False."""
        self.assertFalse(over_heslo("heslo123", "neco-jineho"))

    def test_chybejici_hash(self):
        """Hrac bez hashe (None) nespadne, jen vrati False."""
        self.assertFalse(over_heslo("heslo123", None))


class TestHesloZWebu(unittest.TestCase):
    """Heslo ulozene webem (generate_password_hash) musi jit overit ve hre."""

    def test_nove_heslo_jde_overit(self):
        """Heslo jde overit proti hashi, ktery z nej web vytvoril."""
        self.assertTrue(over_heslo("Vesmir!42", generate_password_hash("Vesmir!42")))

    def test_velka_pismena_rozhoduji(self):
        """Heslo s jinou velikosti pismen neprojde."""
        self.assertFalse(over_heslo("vesmir!42", generate_password_hash("Vesmir!42")))

    def test_hash_neni_heslo(self):
        """V hashi neni heslo citelne."""
        self.assertNotIn("Vesmir!42", generate_password_hash("Vesmir!42"))

    def test_pokazde_jiny_hash(self):
        """Dve registrace se stejnym heslem maji ruzny hash (jina sul)."""
        self.assertNotEqual(generate_password_hash("abc"), generate_password_hash("abc"))


class TestVyhodnotOdznaky(unittest.TestCase):
    """Funkce vyhodnot_odznaky() - hlavne hranice, kdy se odznak zrovna da / neda."""

    def test_zadny_odznak(self):
        """Hra bez sestrelu nedostane zadny odznak."""
        self.assertEqual(vyhodnot_odznaky(vysledek()), [])

    def test_prvni_krev(self):
        """Jeden sestrel da jen odznak Prvni krev."""
        self.assertEqual(vyhodnot_odznaky(vysledek(zniceno=1)), ["prvni_krev"])

    def test_vlna_3_na_hranici(self):
        """Hranice: 3. vlna uz da odznak Prezivsi."""
        self.assertIn("vlna_3", vyhodnot_odznaky(vysledek(vlna=3)))

    def test_vlna_2_nestaci(self):
        """Hranice: 2. vlna na odznak Prezivsi nestaci."""
        self.assertNotIn("vlna_3", vyhodnot_odznaky(vysledek(vlna=2)))

    def test_lovec_na_hranici(self):
        """Hranice: 50 sestrelu uz da odznak Lovec."""
        self.assertIn("lovec", vyhodnot_odznaky(vysledek(zniceno=50)))

    def test_lovec_49_nestaci(self):
        """Hranice: 49 sestrelu na odznak Lovec nestaci."""
        self.assertNotIn("lovec", vyhodnot_odznaky(vysledek(zniceno=49)))

    def test_eso_na_hranici(self):
        """Hranice: 2000 bodu uz da odznak Eso."""
        self.assertIn("eso", vyhodnot_odznaky(vysledek(skore=2000)))

    def test_eso_1999_nestaci(self):
        """Hranice: 1999 bodu na odznak Eso nestaci."""
        self.assertNotIn("eso", vyhodnot_odznaky(vysledek(skore=1999)))

    def test_veteran_na_hranici(self):
        """Hranice: 300 s ve hre uz da odznak Veteran."""
        self.assertIn("veteran", vyhodnot_odznaky(vysledek(cas_s=300)))

    def test_vsechny_odznaky(self):
        """Vysledek splnujici vsechny podminky da vsech pet odznaku."""
        kody = vyhodnot_odznaky(vysledek(skore=2000, vlna=3, zniceno=50, cas_s=300))
        self.assertEqual(sorted(kody), ["eso", "lovec", "prvni_krev", "veteran", "vlna_3"])

    def test_neuplny_vysledek(self):
        """Kdyz ve vysledku chybi udaj, funkce vyvola KeyError."""
        with self.assertRaises(KeyError):
            vyhodnot_odznaky({"skore": 100})


class TestStrela(unittest.TestCase):
    """Trida Strela - pohyb a smazani za okrajem obrazovky."""

    def setUp(self):
        """Pred kazdym testem: prazdna skupina a obrazek strely."""
        self.skupina = pygame.sprite.Group()
        self.img = pygame.Surface((6, 24))

    def test_leti_nahoru(self):
        """Strela se zapornou rychlosti se za 0,1 s posune o 60 px nahoru."""
        strela = Strela(self.img, 400, 300, -600)
        y_pred = strela.y
        strela.update(0.1)
        self.assertAlmostEqual(strela.y, y_pred - 60)

    def test_zmizi_nahore(self):
        """Strela za hornim okrajem zmizi ze skupiny."""
        strela = Strela(self.img, 400, 10, -600)
        self.skupina.add(strela)
        strela.update(0.1)
        self.assertEqual(len(self.skupina), 0)

    def test_zmizi_dole(self):
        """Strela za dolnim okrajem zmizi ze skupiny."""
        strela = Strela(self.img, 400, VYSKA - 5, 300)
        self.skupina.add(strela)
        strela.update(0.1)
        self.assertEqual(len(self.skupina), 0)


class TestHra(unittest.TestCase):
    """Trida Hra - jak se meni stav hry po zasazich a pohybu."""

    def setUp(self):
        """Pred kazdym testem nova hra."""
        self.hra = Hra()

    def strela_na_nepritele(self):
        """Pomocna metoda: polozi strelu hrace primo na prvniho nepritele a vyhodnoti kolize."""
        nepritel = self.hra.nepratele.sprites()[0]
        self.hra.strely.add(Strela(self.hra.obr_strela, nepritel.rect.centerx, nepritel.rect.centery, 0))
        self.hra.kolize()
        return nepritel

    def strela_na_hrace(self):
        """Pomocna metoda: polozi nepratelskou strelu primo na hrace a vyhodnoti kolize."""
        self.hra.strely_nepratel.add(Strela(self.hra.obr_strela_nepritele, self.hra.hrac.rect.centerx,
                                            self.hra.hrac.rect.centery, 0))
        self.hra.kolize()

    def test_zacatek_hry(self):
        """Nova hra ma 0 bodu, plne zivoty a 1. vlnu."""
        self.assertEqual((self.hra.skore, self.hra.zivoty, self.hra.vlna), (0, ZIVOTY, 1))

    def test_pocet_nepratel(self):
        """Prvni vlna ma 4 x 8 = 32 nepratel."""
        self.assertEqual(len(self.hra.nepratele), 32)   # 4 radky x 8 sloupcu

    def test_sestreleni_prida_body(self):
        """Zasah nepritele prida jeho body ke skore."""
        nepritel = self.strela_na_nepritele()
        self.assertEqual(self.hra.skore, nepritel.body)

    def test_sestreleny_nepritel_zmizi(self):
        """Zasazeny nepritel zmizi z formace."""
        nepritel = self.strela_na_nepritele()
        self.assertNotIn(nepritel, self.hra.nepratele)

    def test_zasah_ubere_zivot(self):
        """Zasah hrace ubere jeden zivot."""
        self.strela_na_hrace()
        self.assertEqual(self.hra.zivoty, ZIVOTY - 1)

    def test_posledni_zivot_ukonci_hru(self):
        """Zasah pri poslednim zivotu ukonci hru."""
        self.hra.zivoty = 1
        self.strela_na_hrace()
        self.assertTrue(self.hra.konec)

    def test_hrac_nevyjede_vlevo(self):
        """Hranice: hrac drzi sipku vlevo, ale nesmi opustit obrazovku."""
        for _ in range(100):
            self.hra.update(0.05, KlavesyTest({pygame.K_LEFT: True}))
        self.assertEqual(self.hra.hrac.rect.left, 0)

    def test_hrac_nevyjede_vpravo(self):
        """Hranice: hrac drzi sipku vpravo, ale nesmi opustit obrazovku."""
        for _ in range(100):
            self.hra.update(0.05, KlavesyTest({pygame.K_RIGHT: True}))
        self.assertEqual(self.hra.hrac.rect.right, SIRKA)

    def test_formace_u_okraje_klesne(self):
        """Formace za okrajem obrazovky klesne niz."""
        nepritel = self.hra.nepratele.sprites()[0]
        y_pred = nepritel.rect.y
        for n in self.hra.nepratele:
            n.posun(SIRKA, 0)          # cela formace za pravy okraj
        self.hra.pohyb_formace(0)
        self.assertGreater(nepritel.rect.y, y_pred)

    def test_formace_u_hrace_ukonci_hru(self):
        """Formace, ktera doleti k hraci, ukonci hru."""
        for n in self.hra.nepratele:
            n.posun(0, self.hra.hrac.rect.top - n.rect.bottom)
        self.hra.pohyb_formace(0)
        self.assertTrue(self.hra.konec)

    def test_dalsi_vlna(self):
        """Po zniceni vsech nepratel zacne 2. vlna."""
        self.hra.nepratele.empty()
        self.hra.update(0.01, KlavesyTest({}))
        self.assertEqual(self.hra.vlna, 2)

    def test_dalsi_vlna_je_rychlejsi(self):
        """Dalsi vlna se pohybuje rychleji nez predchozi."""
        rychlost = self.hra.rychlost
        self.hra.nepratele.empty()
        self.hra.update(0.01, KlavesyTest({}))
        self.assertGreater(self.hra.rychlost, rychlost)


if __name__ == "__main__":
    unittest.main(verbosity=2)
