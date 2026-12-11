# Pomocne funkce pro XAMPP (najit slozku, spustit MySQL)
# pouzivam je ve spustit_web.py a nahrat_databazi.py

import os
import socket
import subprocess
import time

KOREN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


# najde slozku s XAMPP (C:\xampp, C:\xampp1, D:\xampp ...), kdyz neni, vrati None
def najdi_xampp():
    for disk in ("C:\\", "D:\\", "E:\\"):
        try:
            slozky = sorted(os.listdir(disk))
        except OSError:
            continue
        for nazev in slozky:
            slozka = os.path.join(disk, nazev)
            if nazev.lower().startswith("xampp") and os.path.exists(os.path.join(slozka, "mysql", "bin", "mysqld.exe")):
                return slozka
    return None


# bezi neco na danem portu?
def port_bezi(port):
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=0.5):
            return True
    except OSError:
        return False


# spusti MySQL z XAMPP, kdyz jeste nebezi; vraci True kdyz MySQL bezi
def spust_mysql(xampp):
    if port_bezi(3306):
        print("MySQL uz bezi.")
        return True
    print("Spoustim MySQL z", xampp, "...")
    mysqld = os.path.join(xampp, "mysql", "bin", "mysqld.exe")
    ini = os.path.join(xampp, "mysql", "bin", "my.ini")
    # MySQL spoustim samostatne, aby bezela i po zavreni skriptu
    subprocess.Popen([mysqld, "--defaults-file=" + ini, "--standalone"], cwd=xampp,
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                     creationflags=0x00000008 | 0x00000200)
    for i in range(30):
        if port_bezi(3306):
            print("MySQL bezi.")
            return True
        time.sleep(0.5)
    print("MySQL se nepodarilo spustit. Zkus ji zapnout v XAMPP Control Panelu.")
    return False
