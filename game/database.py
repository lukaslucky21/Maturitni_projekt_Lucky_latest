# Prace s databazi - SQL dotazy pisu rucne s parametry %s (bez ORM)
# Kdyz databaze nebezi, hra nesmi spadnout - vysledek se pak ulozi aspon do souboru.
import json
from datetime import datetime

import mysql.connector
from werkzeug.security import check_password_hash

from settings import HOST, USER, PASSWORD, DATABASE, SOUBOR_LOKALNI


def over_heslo(heslo, ulozeny_hash):
    """Overi heslo proti hashi z databaze. Hash vytvari web pres generate_password_hash, tak ho overuju stejnou knihovnou."""
    try:
        return check_password_hash(ulozeny_hash, heslo)
    except (ValueError, AttributeError, TypeError):
        return False   # spatny nebo chybejici hash beru jako spatne heslo


def uloz_lokalne(jmeno, vysledek):
    """Kdyz hraje host nebo nebezi databaze, ulozim vysledek aspon do lokalni_skore.json."""
    data = []
    try:
        with open(SOUBOR_LOKALNI, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        pass
    data.append({"prezdivka": jmeno, "skore": vysledek["skore"], "vlna": vysledek["vlna"],
                 "datum": datetime.now().strftime("%Y-%m-%d %H:%M")})
    with open(SOUBOR_LOKALNI, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


class Databaze:
    """Spojeni hry s databazi astro_strike."""

    def __init__(self):
        """Pri startu hry se rovnou zkusim pripojit."""
        self.spojeni = None
        self.pripoj()

    def pripoj(self):
        """Zkusi se pripojit, vrati True kdyz se to povedlo."""
        try:
            self.spojeni = mysql.connector.connect(
                host=HOST,              # adresa databazoveho serveru
                user=USER,              # uzivatelske jmeno
                password=PASSWORD,      # heslo
                database=DATABASE,      # nazev databaze
                connection_timeout=3    # kdyz MySQL nebezi, nechci aby hra dlouho cekala
            )
        except mysql.connector.Error:
            self.spojeni = None
        return self.spojeni is not None

    def online(self):
        """Zkontroluje, jestli databaze bezi. Kdyz spojeni spadlo, zkusim se pripojit znovu."""
        if self.spojeni is None:
            return self.pripoj()
        try:
            self.spojeni.ping(reconnect=True, attempts=1, delay=0)
            return True
        except mysql.connector.Error:
            self.spojeni = None
            return False

    def vyber(self, sql, parametry=()):
        """Provede SELECT a vrati radky jako slovniky, pri chybe None."""
        if not self.online():
            return None
        try:
            kurzor = self.spojeni.cursor(dictionary=True)
            kurzor.execute(sql, parametry)
            radky = kurzor.fetchall()
            kurzor.close()
            self.spojeni.commit()   # bez commitu mi MySQL vracela stara data (transakce zustala otevrena)
            return radky
        except mysql.connector.Error:
            return None

    def prihlas(self, prezdivka, heslo):
        """Vrati (radek hrace, "") nebo (None, chybova zprava)."""
        radky = self.vyber("SELECT id_hrace, prezdivka, heslo_hash FROM hraci WHERE prezdivka = %s",
                           (prezdivka,))
        if radky is None:
            return None, "Databáze není dostupná."
        if not radky or not over_heslo(heslo, radky[0]["heslo_hash"]):
            return None, "Špatná přezdívka nebo heslo."
        return radky[0], ""

    def zebricek(self):
        """TOP 10 her (JOIN hraci a hry, ORDER BY skore)."""
        return self.vyber("SELECT h.prezdivka, g.skore, g.vlna FROM hry g "
                          "JOIN hraci h ON h.id_hrace = g.id_hrace "
                          "ORDER BY g.skore DESC LIMIT 10")

    def uloz_hru(self, id_hrace, vysledek, kody_odznaku):
        """Ulozi hru a nove odznaky v jedne transakci. Vrati kody novych odznaku, pri chybe None."""
        if not self.online():
            return None
        try:
            kurzor = self.spojeni.cursor()
            kurzor.execute("INSERT INTO hry (id_hrace, skore, vlna, cas_s, zniceno) VALUES (%s, %s, %s, %s, %s)",
                           (id_hrace, vysledek["skore"], vysledek["vlna"], vysledek["cas_s"], vysledek["zniceno"]))
            nove = []
            for kod in kody_odznaku:
                # INSERT IGNORE - kdyz uz hrac odznak ma, preskoci se (primarni klic je id_hrace + id_odznaku)
                kurzor.execute("INSERT IGNORE INTO hraci_odznaky (id_hrace, id_odznaku) "
                               "SELECT %s, id_odznaku FROM odznaky WHERE kod = %s", (id_hrace, kod))
                if kurzor.rowcount == 1:
                    nove.append(kod)
            self.spojeni.commit()
            kurzor.close()
            return nove
        except mysql.connector.Error:
            try:
                self.spojeni.rollback()
            except mysql.connector.Error:
                pass
            return None

    def zavri(self):
        """Zavre spojeni pri ukonceni hry."""
        if self.spojeni is not None:
            self.spojeni.close()
