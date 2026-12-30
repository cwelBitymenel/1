import json, shutil, subprocess, sys, threading, webbrowser
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog, ttk
from pathlib import Path
import requests
import minecraft_launcher_lib as mll

CLIENT_ID = "WPISZ_TU_SWOJE_CLIENT_ID"   # z portalu Azure
REDIRECT = "http://localhost:8080/callback"
MOD_VERSION = "1.21.4"   # tylko tu działa menu PEPSI
HERE = Path(getattr(sys, "_MEIPASS", Path(__file__).parent))
GAME = Path.home() / ".pepsiclient"

def status(text):
    root.after(0, lambda: info.config(text=text))

def ask(url):
    """Logowanie w przeglądarce; wywoływane z głównego wątku."""
    webbrowser.open(url)
    return simpledialog.askstring("Logowanie Microsoft",
        "Zaloguj się, a potem wklej tu cały adres strony, na którą Cię przekierowało:")

account = None

def with_account(action):
    """Loguje raz na uruchomienie launchera, potem wykonuje action(konto) w tle."""
    if CLIENT_ID.startswith("WPISZ"):
        return messagebox.showerror("PEPSI CLIENT", "Najpierw wpisz CLIENT_ID (INSTRUKCJA.txt).")
    code = verifier = None
    if account is None:
        try:
            url, state, verifier = mll.microsoft_account.get_secure_login_data(CLIENT_ID, REDIRECT)
            answer = ask(url)
            if not answer:
                return
            code = mll.microsoft_account.parse_auth_code_url(answer, state)
        except Exception as e:
            return messagebox.showerror("Błąd logowania", str(e))
    for widget in (button, skin_button):
        widget.config(state="disabled")

    def work():
        global account
        try:
            if account is None:
                status("Logowanie...")
                account = mll.microsoft_account.complete_login(CLIENT_ID, None, REDIRECT, code, verifier)
            action(account)
        except Exception as e:
            status(f"Błąd: {e}")
        finally:
            root.after(0, lambda: [w.config(state="normal") for w in (button, skin_button)])

    threading.Thread(target=work, daemon=True).start()

def play():
    version, ram = version_box.get(), ram_box.get()

    def launch(acc):
        status("Pobieranie gry (za pierwszym razem kilka minut)...")
        folder = GAME / "instances" / version   # osobne światy dla każdej wersji
        folder.mkdir(parents=True, exist_ok=True)
        if version == MOD_VERSION:
            loader = mll.fabric.get_latest_loader_version()
            mll.fabric.install_fabric(version, str(GAME), loader_version=loader)
            (folder / "mods").mkdir(exist_ok=True)
            shutil.copy(HERE / "pepsi-client-1.0.0.jar", folder / "mods")
            version_id = f"fabric-loader-{loader}-{version}"
        else:
            mll.install.install_minecraft_version(version, str(GAME))
            version_id = version
        options = {"username": acc["name"], "uuid": acc["id"], "token": acc["access_token"],
                   "launcherName": "PEPSI CLIENT", "gameDirectory": str(folder),
                   "jvmArguments": [f"-Xmx{ram}"]}
        cmd = mll.command.get_minecraft_command(version_id, str(GAME), options)
        status("Gra uruchomiona")
        subprocess.run(cmd, cwd=folder)
        status("Gotowy")

    with_account(launch)

def change_skin():
    path = filedialog.askopenfilename(title="Wybierz skin", filetypes=[("Skin PNG", "*.png")])
    if not path:
        return
    slim = messagebox.askyesno("Skin", "Czy to skin z cienkimi rękami (model Alex)?")

    def upload(acc):
        status("Wysyłanie skina...")
        with open(path, "rb") as f:
            r = requests.post("https://api.minecraftservices.com/minecraft/profile/skins",
                              headers={"Authorization": f"Bearer {acc['access_token']}"},
                              data={"variant": "slim" if slim else "classic"},
                              files={"file": ("skin.png", f, "image/png")}, timeout=30)
        r.raise_for_status()
        status("Skin zmieniony")

    with_account(upload)

root = tk.Tk()
root.title("PEPSI CLIENT")
root.geometry("900x520")
root.resizable(False, False)
c = tk.Canvas(root, width=900, height=520, bg="#050a1e", highlightthickness=0)
c.pack()
c.create_rectangle(0, 0, 900, 60, fill="#0a1a66", width=0)
c.create_rectangle(0, 60, 900, 64, fill="#e3173e", width=0)
c.create_text(30, 30, text="PEPSI CLIENT", fill="white", font=("Segoe UI", 18, "bold"), anchor="w")
c.create_text(450, 210, text="PEPSI", fill="white", font=("Segoe UI", 90, "bold"))
c.create_text(450, 300, text="C L I E N T", fill="#8fa4ff", font=("Segoe UI", 20))
c.create_text(30, 430, text=f"PEPSI CLIENT", fill="white", font=("Segoe UI", 16, "bold"), anchor="w")
button = tk.Button(root, text="▶  GRAJ", command=play, bg="#e3173e", fg="white",
                   activebackground="#3a66ff", relief="flat", font=("Segoe UI", 16, "bold"))
c.create_window(30, 475, window=button, anchor="w", width=200, height=48)
info = tk.Label(root, text="Gotowy", bg="#050a1e", fg="#aab4e0")
c.create_window(250, 475, window=info, anchor="w")
try:
    versions = [v["id"] for v in mll.utils.get_version_list() if v["type"] == "release"]
except Exception:
    versions = [MOD_VERSION]
version_box = ttk.Combobox(root, values=versions, state="readonly", width=12)
version_box.set(MOD_VERSION)
c.create_window(30, 390, window=version_box, anchor="w")
ram_box = ttk.Combobox(root, values=["2G", "4G", "6G", "8G"], state="readonly", width=5)
ram_box.set("2G")
c.create_window(170, 390, window=ram_box, anchor="w")
skin_button = tk.Button(root, text="Zmień skin", command=change_skin, bg="#151c40", fg="white",
                        relief="flat", font=("Segoe UI", 12))
c.create_window(870, 475, window=skin_button, anchor="e", width=140, height=40)
root.mainloop()
