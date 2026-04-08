

import threading
import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path

try:
    from yearbook_generator import run_yearbook
except Exception:
    run_yearbook = None


class YearbookGUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Yearbook")
        fixed_width = 540
        fixed_height = 360
        self.geometry(f"{fixed_width}x{fixed_height}")
        self.resizable(False, False)
        try:
            self.minsize(fixed_width, fixed_height)
            self.maxsize(fixed_width, fixed_height)
        except Exception:
            pass
        try:
            import os, sys

            debug_mode = os.environ.get("YEARBOOK_GUI_DEBUG") == "1" or "--debug" in sys.argv
            if debug_mode:
                self.after(100, lambda: messagebox.showinfo("Alerte", "Veuillez générer un YearBook maintenant."))
        except Exception:
            pass
        self.create_widgets()

    def create_widgets(self):
        frm = ttk.Frame(self, padding=12)
        frm.pack(fill=tk.BOTH, expand=True)

        ttk.Label(frm, text="Dossier data:").grid(column=0, row=0, sticky=tk.W)
        self.data_var = tk.StringVar(value="data")
        ttk.Entry(frm, textvariable=self.data_var, width=40).grid(column=1, row=0, sticky=tk.W)

        ttk.Label(frm, text="Dossier ressources:").grid(column=0, row=1, sticky=tk.W)
        self.res_var = tk.StringVar(value="ressources")
        ttk.Entry(frm, textvariable=self.res_var, width=40).grid(column=1, row=1, sticky=tk.W)

        ttk.Label(frm, text="Format:").grid(column=0, row=2, sticky=tk.W)
        self.format_var = tk.StringVar(value="landscape")
        ttk.OptionMenu(frm, self.format_var, "landscape", "landscape", "portrait").grid(column=1, row=2, sticky=tk.W)

        self.quotes_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(frm, text="Afficher les citations", variable=self.quotes_var).grid(column=1, row=3, sticky=tk.W)

        self.bw_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(frm, text="Noir et blanc (photos)", variable=self.bw_var).grid(column=1, row=4, sticky=tk.W)

        ttk.Label(frm, text="DPI:").grid(column=0, row=5, sticky=tk.W)
        self.dpi_var = tk.IntVar(value=75)
        ttk.Entry(frm, textvariable=self.dpi_var, width=10).grid(column=1, row=5, sticky=tk.W)

        ttk.Label(frm, text="Fichier de sortie:").grid(column=0, row=6, sticky=tk.W)
        self.out_var = tk.StringVar(value="yearbook_from_gui.pdf")
        ttk.Entry(frm, textvariable=self.out_var, width=40).grid(column=1, row=6, sticky=tk.W)

        ttk.Label(frm, text="Nom de la promotion:").grid(column=0, row=7, sticky=tk.W)
        self.promo_var = tk.StringVar(value="Bachelor 1 - SUPINFO Tours - 2025-2026")
        ttk.Entry(frm, textvariable=self.promo_var, width=40).grid(column=1, row=7, sticky=tk.W)

        self.gen_btn = ttk.Button(frm, text="Générer", command=self.on_generate)
        self.gen_btn.grid(column=1, row=8, sticky=tk.E, pady=12)

        self.close_after_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(frm, text="Fermer après génération", variable=self.close_after_var).grid(column=0, row=8, sticky=tk.W)

        self.status_var = tk.StringVar(value="Prêt")
        ttk.Label(frm, textvariable=self.status_var).grid(column=0, row=9, columnspan=2, sticky=tk.W)

    def on_generate(self):
        if run_yearbook is None:
            messagebox.showerror("Erreur", "La fonction run_yearbook n'est pas disponible. Assure-toi que yearbook_generator.py est importable.")
            return
        data = self.data_var.get()
        ressources = self.res_var.get()
        fmt = self.format_var.get()
        with_quotes = self.quotes_var.get()
        bw = self.bw_var.get()
        dpi = int(self.dpi_var.get() or 75)
        out = self.out_var.get()
        promo = self.promo_var.get()

        self.gen_btn.config(state=tk.DISABLED)
        self.status_var.set("Génération en cours...")

        def worker():
            try:
                run_yearbook(data, ressources, out, fmt, with_quotes, bw, dpi, promo)
                self.after(0, lambda: self.on_done(success=True, out=out))
            except Exception as e:
                self.after(0, lambda: self.on_done(success=False, err=str(e)))

        t = threading.Thread(target=worker, daemon=True)
        t.start()

    def on_done(self, success: bool, out: str = None, err: str = None):
        self.gen_btn.config(state=tk.NORMAL)
        if success:
            self.status_var.set(f"Génération terminée: {out}")
            messagebox.showinfo("Terminé", f"Yearbook généré: {out}")
            if self.close_after_var.get():
                try:
                    self.destroy()
                except Exception:
                    pass
        else:
            self.status_var.set("Erreur lors de la génération")
            messagebox.showerror("Erreur", f"Erreur pendant la génération:\n{err}")


def main():
    app = YearbookGUI()
    app.mainloop()


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Lance l'interface graphique du Yearbook")
    parser.add_argument("--debug", action="store_true", help="Activer le mode debug")
    args = parser.parse_args()

    if args.debug:
        print("[DEBUG] Lancement en mode debug — la fenêtre sera forcée au premier plan si possible")
        try:
            app = YearbookGUI()
            app.update_idletasks()
            app.attributes("-topmost", True)
            app.lift()
            app.after(200, lambda: app.attributes("-topmost", False))
            app.mainloop()
        except Exception:
            import traceback

            traceback.print_exc()
            raise
    else:
        main()
