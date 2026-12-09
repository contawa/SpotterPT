import tkinter as tk
from tkinter import ttk

class SpotterApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("SpotterPT - ADR & Foley")
        self.geometry("420x260")

        label = ttk.Label(self, text="SpotterPT listo para despegar", font=("Helvetica", 14))
        label.pack(pady=30)

        btn = ttk.Button(self, text="Probar botón", command=lambda: label.config(text="¡Funcionando al 100%!"))
        btn.pack(pady=10)

if __name__ == "__main__":
    app = SpotterApp()
    app.mainloop()
