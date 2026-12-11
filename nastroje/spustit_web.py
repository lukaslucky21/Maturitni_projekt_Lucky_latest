# Pomocny skript: spusti MySQL z XAMPP (kdyz nebezi) a Flask web a otevre ho v prohlizeci
# web bezi na http://localhost:5000, dokud skript nezastavim

import os
import sys
import subprocess
import time
import webbrowser

from xampp import KOREN, najdi_xampp, port_bezi, spust_mysql

PORT = 5000
ADRESA = "http://localhost:" + str(PORT) + "/"

xampp = najdi_xampp()
if xampp is None:
    print("XAMPP nebyl nalezen (hledam slozky xampp* na discich C:, D:, E:)")
    sys.exit(1)

spust_mysql(xampp)

if port_bezi(PORT):
    print("Web uz bezi, jen ho otviram:", ADRESA)
    webbrowser.open(ADRESA)
    sys.exit(0)

aplikace = os.path.join(KOREN, "web", "app.py")
print("Spoustim Flask web:", ADRESA)
# sys.executable je Python z venv, ve kterem bezi i tenhle skript
server = subprocess.Popen([sys.executable, aplikace], cwd=os.path.join(KOREN, "web"))
time.sleep(2)
webbrowser.open(ADRESA)
print("Web bezi. Zastavis ho cervenym ctverecem (Stop) nahore ve VS Code.")
try:
    server.wait()
except KeyboardInterrupt:
    server.terminate()
