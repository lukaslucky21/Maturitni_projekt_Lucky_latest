# Pomocny skript: nahraje database/schema.sql do MySQL v XAMPP
# Pozor: databazi astro_strike to smaze a vytvori znovu se vzorovymi daty

import os
import sys
import subprocess

from xampp import KOREN, najdi_xampp, spust_mysql

xampp = najdi_xampp()
if xampp is None:
    print("XAMPP nebyl nalezen.")
    sys.exit(1)
if not spust_mysql(xampp):
    sys.exit(1)

mysql = os.path.join(xampp, "mysql", "bin", "mysql.exe")
schema = os.path.join(KOREN, "database", "schema.sql")

print("Nahravam", schema, "...")
with open(schema, "rb") as f:
    vysledek = subprocess.run([mysql, "-u", "root", "--default-character-set=utf8mb4"], stdin=f,
                              capture_output=True)
if vysledek.returncode != 0:
    print("CHYBA:", vysledek.stderr.decode("utf-8", "replace"))
    sys.exit(1)

# kontrola - kolik je v tabulkach radku
kontrola = subprocess.run(
    [mysql, "-u", "root", "--default-character-set=utf8mb4", "-e",
     "SELECT 'hraci' AS tabulka, COUNT(*) AS radku FROM astro_strike.hraci "
     "UNION ALL SELECT 'hry', COUNT(*) FROM astro_strike.hry "
     "UNION ALL SELECT 'odznaky', COUNT(*) FROM astro_strike.odznaky "
     "UNION ALL SELECT 'hraci_odznaky', COUNT(*) FROM astro_strike.hraci_odznaky"],
    capture_output=True)
print(kontrola.stdout.decode("utf-8", "replace"))
print("Databaze je pripravena.")
