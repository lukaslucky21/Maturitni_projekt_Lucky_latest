# ASTRO STRIKE - hlavni soubor hry (prihlaseni, menu, hra, konec hry, zebricek)
import pygame

from settings import *
from database import Databaze, uloz_lokalne
from hra import Hra, ODZNAKY, vyhodnot_odznaky, text, zvuk, prehraj, pismo

POLOZKY_MENU = ["HRÁT", "ŽEBŘÍČEK", "ZMĚNIT HRÁČE", "KONEC"]


class Aplikace:
    """Okno hry a prepinani obrazovek (stavu)."""

    def __init__(self):
        """Otevre okno, nacte fonty a zvuk a nastavi vychozi obrazovku prihlaseni."""
        pygame.init()
        self.okno = pygame.display.set_mode((SIRKA, VYSKA))
        pygame.display.set_caption("ASTRO STRIKE")
        self.hodiny = pygame.time.Clock()
        self.pismo = pismo(14)       # Press Start 2P, bezny text
        self.male = pismo(10)        # napovedy dole na obrazovce
        self.nadpis = pismo(40)      # nazev hry
        self.zvuk_konec = zvuk("konec.ogg")
        self.db = Databaze()

        self.stav = "prihlaseni"     # prihlaseni, menu, hra, konec, zebricek
        self.bezi = True
        self.jmeno = ""              # text v poli prezdivka
        self.heslo = ""              # text v poli heslo
        self.pole = 0                # 0 = pise se prezdivka, 1 = heslo
        self.zprava = ""
        self.hrac = None             # radek z tabulky hraci, None = host
        self.vyber = 0               # vybrana polozka menu
        self.hra = None
        self.radky = []              # text na obrazovce konce hry nebo zebricku

    # ------------------------------------------------------------ vstupy

    def udalosti(self):
        """Zpracuje klavesy a zavreni okna."""
        for u in pygame.event.get():
            if u.type == pygame.QUIT:
                self.bezi = False
            elif u.type != pygame.KEYDOWN:
                continue
            elif self.stav == "prihlaseni":
                self.klavesa_prihlaseni(u)
            elif self.stav == "menu":
                self.klavesa_menu(u)
            elif self.stav == "hra" and u.key == pygame.K_ESCAPE:
                self.stav = "menu"
            elif self.stav in ("konec", "zebricek") and u.key in (pygame.K_RETURN, pygame.K_ESCAPE):
                self.stav = "menu"

    def klavesa_prihlaseni(self, u):
        """Psani prezdivky a hesla. Tab = dalsi pole, Enter = prihlasit, Esc = hrat jako host."""
        if u.key == pygame.K_TAB:
            self.pole = 1 - self.pole
        elif u.key == pygame.K_RETURN:
            self.prihlas()
        elif u.key == pygame.K_ESCAPE:
            self.hrac = None
            self.stav = "menu"
        elif u.key == pygame.K_BACKSPACE:
            if self.pole == 0:
                self.jmeno = self.jmeno[:-1]
            else:
                self.heslo = self.heslo[:-1]
        elif u.unicode.isprintable() and u.unicode:
            if self.pole == 0 and len(self.jmeno) < 30:
                self.jmeno += u.unicode
            elif self.pole == 1 and len(self.heslo) < 30:
                self.heslo += u.unicode

    def prihlas(self):
        """Overi prezdivku a heslo v databazi. Ucet si hrac zaklada na webu."""
        if not self.jmeno or not self.heslo:
            self.zprava = "Vyplň přezdívku i heslo."
            return
        hrac, chyba = self.db.prihlas(self.jmeno, self.heslo)
        self.heslo = ""
        if hrac is None:
            self.zprava = chyba
        else:
            self.hrac = hrac
            self.zprava = ""
            self.stav = "menu"

    def klavesa_menu(self, u):
        """Sipky vyberou polozku, Enter ji potvrdi."""
        if u.key == pygame.K_UP:
            self.vyber = (self.vyber - 1) % len(POLOZKY_MENU)
        elif u.key == pygame.K_DOWN:
            self.vyber = (self.vyber + 1) % len(POLOZKY_MENU)
        elif u.key == pygame.K_RETURN:
            polozka = POLOZKY_MENU[self.vyber]
            if polozka == "HRÁT":
                self.hra = Hra()
                self.stav = "hra"
            elif polozka == "ŽEBŘÍČEK":
                self.nacti_zebricek()
            elif polozka == "ZMĚNIT HRÁČE":
                self.stav = "prihlaseni"
            else:
                self.bezi = False

    # ------------------------------------------------------------ databaze

    def dokonci_hru(self):
        """Po konci hry ulozi vysledek do databaze (nebo do souboru) a pripravi obrazovku konce."""
        prehraj(self.zvuk_konec)
        vysledek = self.hra.vysledek()
        self.radky = ["Skóre: " + str(vysledek["skore"]), "Vlna: " + str(vysledek["vlna"]),
                      "Sestřeleno: " + str(vysledek["zniceno"]), ""]
        nove = None
        if self.hrac is not None:
            nove = self.db.uloz_hru(self.hrac["id_hrace"], vysledek, vyhodnot_odznaky(vysledek))
        if nove is None:
            uloz_lokalne(self.jmeno_hrace(), vysledek)
            self.radky.append("Výsledek uložen jen lokálně.")
        else:
            self.radky.append("Výsledek uložen do databáze.")
            for kod in nove:
                self.radky.append("Nový odznak: " + ODZNAKY[kod])
        self.stav = "konec"

    def nacti_zebricek(self):
        """Nacte TOP 10 z databaze."""
        data = self.db.zebricek()
        if data is None:
            self.radky = ["Databáze neběží."]
        else:
            self.radky = [str(i + 1) + ". " + r["prezdivka"] + "  " + str(r["skore"]) + " b.  vlna " + str(r["vlna"])
                          for i, r in enumerate(data)]
        self.stav = "zebricek"

    def jmeno_hrace(self):
        """Prezdivka prihlaseneho hrace, jinak HOST."""
        return self.hrac["prezdivka"] if self.hrac else "HOST"

    # ------------------------------------------------------------ kresleni

    def kresli(self):
        """Vykresli aktualni obrazovku."""
        if self.stav == "hra":
            self.hra.kresli(self.okno)
            return
        self.okno.fill(POZADI)
        text(self.okno, self.nadpis, "ASTRO STRIKE", SIRKA // 2, 90, ZLUTA)
        if self.stav == "prihlaseni":
            text(self.okno, self.pismo, "PŘIHLÁŠENÍ (účet z webu)", SIRKA // 2, 190)
            pole = [("Přezdívka: ", self.jmeno), ("Heslo: ", "*" * len(self.heslo))]
            for i, (popis, obsah) in enumerate(pole):
                kurzor = "_" if self.pole == i else ""
                text(self.okno, self.pismo, popis + obsah + kurzor, SIRKA // 2, 260 + i * 50,
                     ZLUTA if self.pole == i else BILA)
            text(self.okno, self.pismo, self.zprava, SIRKA // 2, 380, CERVENA)
            text(self.okno, self.male, "Tab = další pole   Enter = přihlásit   Esc = hrát jako host",
                 SIRKA // 2, 520, SEDA)
        elif self.stav == "menu":
            for i, polozka in enumerate(POLOZKY_MENU):
                barva = ZLUTA if i == self.vyber else BILA
                text(self.okno, self.pismo, ("> " if i == self.vyber else "") + polozka, SIRKA // 2, 220 + i * 50, barva)
            stav_db = "DB: online" if self.db.spojeni else "DB: offline"
            text(self.okno, self.male, "Pilot: " + self.jmeno_hrace() + "   " + stav_db, SIRKA // 2, 520, SEDA)
        else:
            nadpis = "KONEC HRY" if self.stav == "konec" else "ŽEBŘÍČEK TOP 10"
            text(self.okno, self.pismo, nadpis, SIRKA // 2, 170, ZLUTA)
            for i, radek in enumerate(self.radky):
                text(self.okno, self.pismo, radek, SIRKA // 2, 220 + i * 30)
            text(self.okno, self.male, "Enter = zpět do menu", SIRKA // 2, 560, SEDA)

    # ------------------------------------------------------------ hlavni smycka

    def spust(self):
        """Hlavni smycka: udalosti -> update -> kresleni, 60x za sekundu."""
        while self.bezi:
            dt = min(self.hodiny.tick(FPS) / 1000, 0.1)   # dt omezim na 0.1 s, aby po zaseknuti okna nic neproletelo skrz
            self.udalosti()
            if self.stav == "hra":
                self.hra.update(dt, pygame.key.get_pressed())
                if self.hra.konec:
                    self.dokonci_hru()
            self.kresli()
            pygame.display.flip()
        self.db.zavri()
        pygame.quit()


if __name__ == "__main__":
    Aplikace().spust()
