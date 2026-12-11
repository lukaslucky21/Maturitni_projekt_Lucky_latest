# ASTRO STRIKE - web ve Flasku
# spoustim ho z hlavni slozky (s aktivnim venv): python web/app.py
# bezi pak na http://localhost:5000
import os

import mysql.connector
from flask import Flask, render_template, request, redirect, url_for, session
from werkzeug.security import generate_password_hash, check_password_hash

from pripojeni import HOST, USER, PASSWORD, DATABASE

app = Flask(__name__)

# secret_key nechci mit v gitu, proto ho beru z promenne prostredi SECRET_KEY.
# Kdyz neni nastavena, vygeneruje se nahodny (po restartu serveru se pak musi hrac prihlasit znovu).
app.secret_key = os.environ.get("SECRET_KEY") or os.urandom(24)


def pripoj():
    """Vytvori nove spojeni s databazi astro_strike."""
    return mysql.connector.connect(
        host=HOST,              # adresa databazoveho serveru
        user=USER,              # uzivatelske jmeno
        password=PASSWORD,      # heslo
        database=DATABASE       # nazev databaze
    )


def dotaz(sql, parametry=()):
    """Provede SELECT a vrati radky (n-tice). Kdyz databaze nebezi, vrati None, at web nespadne."""
    try:
        mydb = pripoj()
        mycursor = mydb.cursor()
        mycursor.execute(sql, parametry)
        radky = mycursor.fetchall()
        mycursor.close()
        mydb.close()
        return radky
    except mysql.connector.Error:
        return None


def cas_text(sekundy):
    """Prevede sekundy na text m:ss (napr. 412 -> 6:52)."""
    return str(sekundy // 60) + ":" + str(sekundy % 60).zfill(2)


# ------------------------------------------------------------ staticke stranky

@app.route("/")
def index():
    """Uvodni stranka o hre."""
    return render_template("index.html", stranka="index")


@app.route("/pravidla")
def pravidla():
    """Pravidla, ovladani, body a odznaky."""
    return render_template("pravidla.html", stranka="pravidla")


@app.route("/databaze")
def databaze():
    """ER diagram a popis tabulek."""
    return render_template("databaze.html", stranka="databaze")


@app.route("/diagramy")
def diagramy():
    """Vyvojove diagramy hry."""
    return render_template("diagramy.html", stranka="diagramy")


@app.route("/autor")
def autor():
    """Informace o autorovi a pouzitych technologiich."""
    return render_template("autor.html", stranka="autor")


# ------------------------------------------------------------ vysledky z databaze

@app.route("/vysledky")
def vysledky():
    """Nejlepsi hry (JOIN, WHERE, LIKE, ORDER BY), statistiky hracu (GROUP BY) a odznaky (M:N)."""
    hledat = request.args.get("hledat", "").strip()
    min_vlna = request.args.get("min_vlna", 1, type=int)

    hry = dotaz("SELECT h.prezdivka, g.skore, g.vlna, g.cas_s, g.zniceno, g.datum "
                "FROM hry g JOIN hraci h ON h.id_hrace = g.id_hrace "
                "WHERE h.prezdivka LIKE %s AND g.vlna >= %s "
                "ORDER BY g.skore DESC, g.cas_s ASC LIMIT 20",
                ("%" + hledat + "%", min_vlna))
    statistiky = dotaz("SELECT h.prezdivka, COUNT(g.id_hry), MAX(g.skore), ROUND(AVG(g.skore)), SUM(g.zniceno) "
                       "FROM hraci h JOIN hry g ON g.id_hrace = h.id_hrace "
                       "GROUP BY h.id_hrace, h.prezdivka "
                       "ORDER BY MAX(g.skore) DESC")
    odznaky = dotaz("SELECT o.nazev, o.popis, COUNT(ho.id_hrace) AS pocet "
                    "FROM odznaky o LEFT JOIN hraci_odznaky ho ON ho.id_odznaku = o.id_odznaku "
                    "GROUP BY o.id_odznaku, o.nazev, o.popis "
                    "ORDER BY pocet DESC, o.id_odznaku")

    return render_template("vysledky.html", stranka="vysledky", hry=hry, statistiky=statistiky,
                           odznaky=odznaky, hledat=hledat, min_vlna=min_vlna, cas_text=cas_text)


# ------------------------------------------------------------ ucty hracu

@app.route("/registrace", methods=["GET", "POST"])
def registrace():
    """Registrace noveho hrace. Heslo se ulozi jen jako hash (generate_password_hash)."""
    chyby = []
    prezdivka = ""
    email = ""
    if request.method == "POST":
        prezdivka = request.form.get("prezdivka", "").strip()
        email = request.form.get("email", "").strip()
        heslo = request.form.get("heslo", "")
        heslo2 = request.form.get("heslo2", "")

        # kontrola vyplneni
        if len(prezdivka) < 3 or len(prezdivka) > 30:
            chyby.append("Přezdívka musí mít 3 až 30 znaků.")
        if "@" not in email or "." not in email:
            chyby.append("E-mail není ve správném tvaru.")
        if len(heslo) < 6:
            chyby.append("Heslo musí mít aspoň 6 znaků.")
        if heslo != heslo2:
            chyby.append("Hesla se neshodují.")

        # kontrola, jestli prezdivka nebo e-mail uz neexistuje
        if len(chyby) == 0:
            radky = dotaz("SELECT COUNT(*) FROM hraci WHERE prezdivka = %s OR email = %s", (prezdivka, email))
            if radky is None:
                chyby.append("Databáze neběží.")
            elif radky[0][0] > 0:
                chyby.append("Přezdívka nebo e-mail už je zaregistrovaný.")

        # ulozeni do databaze
        if len(chyby) == 0:
            try:
                mydb = pripoj()
                mycursor = mydb.cursor()
                mycursor.execute("INSERT INTO hraci (prezdivka, email, heslo_hash) VALUES (%s, %s, %s)",
                                 (prezdivka, email, generate_password_hash(heslo)))
                mydb.commit()
                session["id_hrace"] = mycursor.lastrowid
                session["prezdivka"] = prezdivka
                mycursor.close()
                mydb.close()
                return redirect(url_for("profil"))
            except mysql.connector.Error:
                chyby.append("Registrace se nepovedla, zkus to znovu.")

    return render_template("registrace.html", stranka="registrace", chyby=chyby,
                           prezdivka=prezdivka, email=email)


@app.route("/prihlaseni", methods=["GET", "POST"])
def prihlaseni():
    """Prihlaseni hrace. Heslo se overi funkci check_password_hash."""
    chyba = ""
    prezdivka = ""
    if request.method == "POST":
        prezdivka = request.form.get("prezdivka", "").strip()
        heslo = request.form.get("heslo", "")
        radky = dotaz("SELECT id_hrace, prezdivka, heslo_hash FROM hraci WHERE prezdivka = %s", (prezdivka,))
        if radky is None:
            chyba = "Databáze neběží."
        elif len(radky) == 1 and check_password_hash(radky[0][2], heslo):
            session["id_hrace"] = radky[0][0]
            session["prezdivka"] = radky[0][1]
            return redirect(url_for("profil"))
        else:
            chyba = "Špatná přezdívka nebo heslo."
    return render_template("prihlaseni.html", stranka="prihlaseni", chyba=chyba, prezdivka=prezdivka)


@app.route("/odhlaseni")
def odhlaseni():
    """Odhlaseni - smaze hrace ze session."""
    session.pop("id_hrace", None)
    session.pop("prezdivka", None)
    return redirect(url_for("index"))


@app.route("/profil")
def profil():
    """Profil prihlaseneho hrace: statistiky, jeho hry a odznaky. Bez prihlaseni presmeruje."""
    if "id_hrace" not in session:
        return redirect(url_for("prihlaseni"))
    id_hrace = session["id_hrace"]

    statistiky = dotaz("SELECT COUNT(id_hry), SUM(zniceno), MAX(skore), MAX(vlna), SUM(cas_s) "
                       "FROM hry WHERE id_hrace = %s GROUP BY id_hrace", (id_hrace,))
    hry = dotaz("SELECT skore, vlna, cas_s, zniceno, datum FROM hry "
                "WHERE id_hrace = %s ORDER BY datum DESC", (id_hrace,))
    # vsechny odznaky a ktere z nich hrac ma - vztah M:N pres tabulku hraci_odznaky
    odznaky = dotaz("SELECT o.nazev, o.popis, ho.datum_ziskani FROM odznaky o "
                    "LEFT JOIN hraci_odznaky ho ON ho.id_odznaku = o.id_odznaku AND ho.id_hrace = %s "
                    "ORDER BY o.id_odznaku", (id_hrace,))

    return render_template("profil.html", stranka="profil", statistiky=statistiky, hry=hry,
                           odznaky=odznaky, cas_text=cas_text)


if __name__ == "__main__":
    app.run(debug=True)
