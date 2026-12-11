# Herni logika - hrac, nepratele, strely, vlny a skore
import os
import random

import pygame

from settings import *

# kody odznaku musi sedet s tabulkou odznaky v database/schema.sql
ODZNAKY = {"prvni_krev": "První krev", "vlna_3": "Přeživší", "lovec": "Lovec",
           "eso": "Eso", "veteran": "Veterán"}


def vyhodnot_odznaky(vysledek):
    """Vrati seznam kodu odznaku, ktere hrac v teto hre splnil."""
    kody = []
    if vysledek["zniceno"] >= 1:
        kody.append("prvni_krev")
    if vysledek["vlna"] >= 3:
        kody.append("vlna_3")
    if vysledek["zniceno"] >= 50:
        kody.append("lovec")
    if vysledek["skore"] >= 2000:
        kody.append("eso")
    if vysledek["cas_s"] >= 300:
        kody.append("veteran")
    return kody


def obrazek(nazev, sirka, vyska):
    """Nacte obrazek z assets a zmeni jeho velikost. Kdyz soubor chybi, vratim aspon cerveny obdelnik, at hra nespadne."""
    try:
        img = pygame.image.load(os.path.join(SLOZKA_ASSETU, nazev)).convert_alpha()
        return pygame.transform.smoothscale(img, (sirka, vyska))
    except (pygame.error, FileNotFoundError):
        nahrada = pygame.Surface((sirka, vyska))
        nahrada.fill(CERVENA)
        return nahrada


def zvuk(nazev):
    """Nacte zvuk z assets. Kdyz nejde nacist (chybi soubor nebo zvukovka), vratim None."""
    try:
        return pygame.mixer.Sound(os.path.join(SLOZKA_ASSETU, nazev))
    except (pygame.error, FileNotFoundError):
        return None


def pismo(velikost):
    """Font Press Start 2P (licence OFL, ma ceske znaky). Kdyz chybi, pouziju Consolas."""
    try:
        return pygame.font.Font(os.path.join(SLOZKA_ASSETU, "press_start_2p.ttf"), velikost)
    except (pygame.error, FileNotFoundError):
        return pygame.font.SysFont("consolas", velikost, bold=True)


def prehraj(z):
    """Prehraje zvuk, pokud je nacteny."""
    if z is not None:
        z.play()


def text(okno, pismo, obsah, x, y, barva=BILA):
    """Vypise text se stredem v bode (x, y)."""
    obr = pismo.render(obsah, True, barva)
    okno.blit(obr, obr.get_rect(center=(x, y)))


class Objekt(pygame.sprite.Sprite):
    """Spolecna trida pro hrace, nepratele a strely (obrazek a pozice)."""

    def __init__(self, img, x, y):
        """Ulozi obrazek a postavi objekt stredem na pozici (x, y)."""
        super().__init__()
        self.image = img
        self.rect = img.get_rect(center=(x, y))
        self.x = float(self.rect.x)   # pozici drzim v desetinnych cislech, jinak by se pri malem dt objekt nehnul
        self.y = float(self.rect.y)

    def posun(self, dx, dy):
        """Posune objekt o dx, dy pixelu."""
        self.x += dx
        self.y += dy
        self.rect.topleft = (round(self.x), round(self.y))


class Strela(Objekt):
    """Strela leti svisle (zaporna rychlost = nahoru)."""

    def __init__(self, img, x, y, rychlost):
        """Strela s obrazkem na pozici (x, y) a svislou rychlosti v px/s."""
        super().__init__(img, x, y)
        self.rychlost = rychlost

    def update(self, dt):
        """Posune strelu, za okrajem obrazovky ji smaze."""
        self.posun(0, self.rychlost * dt)
        if self.rect.bottom < 0 or self.rect.top > VYSKA:
            self.kill()


class Nepritel(Objekt):
    """Nepritel ve formaci, za sestreleni dava body."""

    def __init__(self, img, x, y, body):
        """Nepritel s obrazkem na pozici (x, y), ktery za sestreleni da zadane body."""
        super().__init__(img, x, y)
        self.body = body


class Hra:
    """Jedna hra od startu do ztraty vsech zivotu."""

    def __init__(self):
        """Nacte obrazky a zvuky, vytvori hrace a prvni vlnu nepratel."""
        # lode, strely a zvuky jsem vzal z Kenney Space Shooter Redux (CC0)
        self.obr_nepratel = [obrazek("nepritel1.png", 44, 40), obrazek("nepritel2.png", 44, 40),
                             obrazek("nepritel3.png", 44, 40)]
        self.obr_strela = obrazek("strela_hrac.png", 6, 24)
        self.obr_strela_nepritele = obrazek("strela_nepritel.png", 6, 24)
        self.obr_zivot = obrazek("zivot.png", 26, 20)
        self.pozadi = obrazek("pozadi.jpg", SIRKA, VYSKA)   # pozadi galaxie od Freepik (magnific.com)
        self.zvuk_vystrel = zvuk("vystrel.ogg")
        self.zvuk_zasah = zvuk("zasah.ogg")
        self.pismo = pismo(14)

        self.hrac = Objekt(obrazek("hrac.png", 56, 42), SIRKA // 2, VYSKA - 40)
        self.nepratele = pygame.sprite.Group()
        self.strely = pygame.sprite.Group()
        self.strely_nepratel = pygame.sprite.Group()

        self.skore = 0
        self.zivoty = ZIVOTY
        self.zniceno = 0
        self.cas = 0.0
        self.vlna = 0
        self.nabiti = 0.0
        self.do_strelby = STRELBA_NEPRATEL
        self.konec = False
        self.nova_vlna()

    def nova_vlna(self):
        """Vytvori novou formaci nepratel, kazda vlna je rychlejsi."""
        self.vlna += 1
        self.smer = 1                   # 1 = doprava, -1 = doleva
        self.rychlost = RYCHLOST_FORMACE + (self.vlna - 1) * ZRYCHLENI_ZA_VLNU
        self.strely_nepratel.empty()
        for radek in range(RADKY):
            for sloupec in range(SLOUPCE):
                img = self.obr_nepratel[radek % 3]
                self.nepratele.add(Nepritel(img, 120 + sloupec * 70, 80 + radek * 55, BODY[radek]))

    def update(self, dt, klavesy):
        """Jeden krok hry: pohyb, strelba, kolize, dalsi vlna."""
        self.cas += dt
        self.nabiti -= dt

        # pohyb hrace a strelba
        if klavesy[pygame.K_LEFT] or klavesy[pygame.K_a]:
            self.hrac.posun(-RYCHLOST_HRACE * dt, 0)
        if klavesy[pygame.K_RIGHT] or klavesy[pygame.K_d]:
            self.hrac.posun(RYCHLOST_HRACE * dt, 0)
        self.hrac.x = max(0, min(SIRKA - self.hrac.rect.width, self.hrac.x))
        self.hrac.posun(0, 0)
        if klavesy[pygame.K_SPACE] and self.nabiti <= 0:
            self.strely.add(Strela(self.obr_strela, self.hrac.rect.centerx, self.hrac.rect.top, -RYCHLOST_STRELY))
            self.nabiti = NABITI_ZBRANE
            prehraj(self.zvuk_vystrel)

        self.pohyb_formace(dt)
        self.strelba_nepratel(dt)
        self.strely.update(dt)
        self.strely_nepratel.update(dt)
        self.kolize()
        if len(self.nepratele) == 0:
            self.nova_vlna()

    def pohyb_formace(self, dt):
        """Formace jde do strany, u okraje se otoci a klesne. Kdyz dojde k hraci, hra konci."""
        for n in self.nepratele:
            n.posun(self.smer * self.rychlost * dt, 0)
        if any((self.smer == 1 and n.rect.right >= SIRKA) or (self.smer == -1 and n.rect.left <= 0)
               for n in self.nepratele):
            self.smer = -self.smer
            self.rychlost += 5
            for n in self.nepratele:
                n.posun(0, KROK_DOLU)
        if any(n.rect.bottom >= self.hrac.rect.top for n in self.nepratele):
            self.konec = True

    def strelba_nepratel(self, dt):
        """Nahodny nepritel obcas vystreli, v dalsich vlnach casteji."""
        self.do_strelby -= dt
        if self.do_strelby <= 0 and len(self.nepratele) > 0:
            strelec = random.choice(self.nepratele.sprites())
            self.strely_nepratel.add(Strela(self.obr_strela_nepritele, strelec.rect.centerx,
                                            strelec.rect.bottom, RYCHLOST_STRELY_NEPRATEL))
            self.do_strelby = max(0.3, STRELBA_NEPRATEL - 0.1 * (self.vlna - 1))

    def kolize(self):
        """Zasahy nepratel strelami hrace a zasahy hrace strelami nepratel."""
        zasazeni = pygame.sprite.groupcollide(self.nepratele, self.strely, True, True)
        for n in zasazeni:
            self.skore += n.body
            self.zniceno += 1
            prehraj(self.zvuk_zasah)
        if pygame.sprite.spritecollide(self.hrac, self.strely_nepratel, True):
            self.zivoty -= 1
            prehraj(self.zvuk_zasah)
            if self.zivoty <= 0:
                self.konec = True

    def vysledek(self):
        """Vysledek hry pro ulozeni do databaze."""
        return {"skore": self.skore, "vlna": self.vlna, "zniceno": self.zniceno, "cas_s": int(self.cas)}

    def kresli(self, okno):
        """Vykresli pozadi, objekty a horni listu se skore a zivoty."""
        okno.blit(self.pozadi, (0, 0))
        self.nepratele.draw(okno)
        self.strely.draw(okno)
        self.strely_nepratel.draw(okno)
        okno.blit(self.hrac.image, self.hrac.rect)
        okno.blit(self.pismo.render("SKÓRE " + str(self.skore), True, BILA), (10, 10))
        text(okno, self.pismo, "VLNA " + str(self.vlna), SIRKA // 2, 22)
        for i in range(self.zivoty):
            okno.blit(self.obr_zivot, (SIRKA - 40 - i * 32, 10))
