import tkinter as tk
from tkinter import ttk, messagebox

try:
    from ptsl import open_engine
    PTSL_AVAILABLE = True
except ImportError:
    PTSL_AVAILABLE = False


class SpotterApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("SpotterPT - ADR & Foley")
        self.geometry("640x660")
        self.minsize(580, 600)

        # Variables de Foley
        self.foley_cat = tk.StringVar(value="FS")
        self.foley_char = tk.StringVar(value="PROTA")
        self.foley_surface = tk.StringVar(value="Concreto")
        self.foley_shoe = tk.StringVar(value="Tenis")
        self.foley_prop = tk.StringVar(value="")

        # Variables de ADR
        self.adr_char = tk.StringVar(value="PROTA")
        self.adr_type = tk.StringVar(value="SYNC")
        self.adr_reason = tk.StringVar(value="Ruido")
        self.adr_line = tk.StringVar(value="")

        # Vista previa y estado
        self.preview_var = tk.StringVar(value="")
        self.status_var = tk.StringVar(
            value="PTSL listo para conectar con Pro Tools"
            if PTSL_AVAILABLE
            else "Aviso: librería py-ptsl no instalada"
        )

        self._build_ui()
        self._bind_updates()
        self.update_preview()

    def _build_ui(self):
        main = ttk.Frame(self, padding=12)
        main.pack(fill="both", expand=True)

        # Pestañas Foley / ADR
        self.notebook = ttk.Notebook(main)
        self.notebook.pack(fill="x", expand=False)
        self.notebook.bind("<<NotebookTabChanged>>", lambda e: self.update_preview())

        self.foley_tab = ttk.Frame(self.notebook, padding=10)
        self.adr_tab = ttk.Frame(self.notebook, padding=10)

        self.notebook.add(self.foley_tab, text="  Foley  ")
        self.notebook.add(self.adr_tab, text="  ADR  ")

        self._build_foley_tab()
        self._build_adr_tab()

        # --- Vista previa ---
        preview_frame = ttk.LabelFrame(main, text="Vista previa del Cue / Marcador", padding=10)
        preview_frame.pack(fill="x", pady=(12, 8))

        preview_entry = ttk.Entry(
            preview_frame,
            textvariable=self.preview_var,
            font=("Helvetica", 13, "bold"),
            state="readonly",
        )
        preview_entry.pack(fill="x")

        # --- Botones de acción ---
        actions = ttk.Frame(main)
        actions.pack(fill="x", pady=(4, 10))

        ttk.Button(actions, text="Crear Marcador (PT)", command=self.create_pt_marker).pack(side="left", padx=(0, 6))
        ttk.Button(actions, text="Renombrar Clip (PT)", command=self.rename_pt_clip).pack(side="left", padx=(0, 6))
        ttk.Button(actions, text="Copiar", command=self.copy_preview).pack(side="left", padx=(0, 6))
        ttk.Button(actions, text="Limpiar", command=self.clear_fields).pack(side="right")

        # --- Historial rápido ---
        hist_frame = ttk.LabelFrame(main, text="Historial de la sesión", padding=8)
        hist_frame.pack(fill="both", expand=True)

        self.history_list = tk.Listbox(hist_frame, height=6, font=("Courier", 11))
        self.history_list.pack(side="left", fill="both", expand=True)

        scrollbar = ttk.Scrollbar(hist_frame, orient="vertical", command=self.history_list.yview)
        scrollbar.pack(side="right", fill="y")
        self.history_list.config(yscrollcommand=scrollbar.set)

        # Barra de estado
        status_bar = ttk.Label(main, textvariable=self.status_var, anchor="w", foreground="gray")
        status_bar.pack(fill="x", pady=(6, 0))

    def _add_quick_buttons(self, parent, label_text, var, options, allow_entry=False):
        row = ttk.Frame(parent)
        row.pack(fill="x", pady=4)

        ttk.Label(row, text=label_text, width=12, anchor="w").pack(side="left")

        if allow_entry:
            ttk.Entry(row, textvariable=var, width=16).pack(side="left", padx=(0, 6))

        btn_container = ttk.Frame(row)
        btn_container.pack(side="left", fill="x", expand=True)

        for opt in options:
            ttk.Button(
                btn_container,
                text=opt,
                width=max(6, len(opt) + 1),
                command=lambda v=var, val=opt: v.set(val),
            ).pack(side="left", padx=2, pady=1)

    def _build_foley_tab(self):
        self._add_quick_buttons(
            self.foley_tab, "Categoría:", self.foley_cat,
            ["FS", "CLOTH", "PROP", "MOV"]
        )
        self._add_quick_buttons(
            self.foley_tab, "Personaje:", self.foley_char,
            ["PROTA", "SEC", "EXTRA", "MULTI"], allow_entry=True
        )
        self._add_quick_buttons(
            self.foley_tab, "Superficie:", self.foley_surface,
            ["Concreto", "Madera", "Tierra", "Grava", "Metal", "Agua"], allow_entry=True
        )
        self._add_quick_buttons(
            self.foley_tab, "Suela:", self.foley_shoe,
            ["Tenis", "Botas", "Tacones", "Cuero", "Descalzo"], allow_entry=True
        )
        self._add_quick_buttons(
            self.foley_tab, "Prop / Nota:", self.foley_prop,
            ["Puerta", "Vaso", "Llaves", "Celular", "Silla"], allow_entry=True
        )

    def _build_adr_tab(self):
        self._add_quick_buttons(
            self.adr_tab, "Personaje:", self.adr_char,
            ["PROTA", "SEC", "EXTRA", "OFF"], allow_entry=True
        )
        self._add_quick_buttons(
            self.adr_tab, "Tipo:", self.adr_type,
            ["SYNC", "OFF", "EFFORT", "WALLA", "TV"]
        )
        self._add_quick_buttons(
            self.adr_tab, "Razón:", self.adr_reason,
            ["Ruido", "Diccion", "Guion", "Tecnico", "Tono"], allow_entry=True
        )

        line_row = ttk.Frame(self.adr_tab)
        line_row.pack(fill="x", pady=(8, 4))
        ttk.Label(line_row, text="Línea / Nota:", width=12, anchor="w").pack(side="left")
        ttk.Entry(line_row, textvariable=self.adr_line).pack(side="left", fill="x", expand=True)

    def _bind_updates(self):
        for var in (
            self.foley_cat, self.foley_char, self.foley_surface,
            self.foley_shoe, self.foley_prop,
            self.adr_char, self.adr_type, self.adr_reason, self.adr_line,
        ):
            var.trace_add("write", lambda *args: self.update_preview())

    def update_preview(self):
        active_tab = self.notebook.index(self.notebook.select())

        if active_tab == 0:  # Foley
            parts = [
                self.foley_cat.get().strip(),
                self.foley_char.get().strip(),
            ]
            if self.foley_cat.get() == "FS":
                parts.extend([self.foley_surface.get().strip(), self.foley_shoe.get().strip()])
            if self.foley_prop.get().strip():
                parts.append(self.foley_prop.get().strip())
            result = "_".join(p for p in parts if p)
        else:  # ADR
            parts = [
                "ADR",
                self.adr_char.get().strip(),
                self.adr_type.get().strip(),
                self.adr_reason.get().strip(),
            ]
            base = "_".join(p for p in parts if p)
            line = self.adr_line.get().strip()
            result = f'{base} - "{line}"' if line else base

        self.preview_var.set(result)

    def copy_preview(self):
        text = self.preview_var.get()
        if not text:
            return
        self.clipboard_clear()
        self.clipboard_append(text)
        self.history_list.insert(0, f"[CLIPBOARD] {text}")
        self.status_var.set(f"Copiado: {text}")

    def create_pt_marker(self):
        text = self.preview_var.get()
        if not text:
            return
        if not PTSL_AVAILABLE:
            messagebox.showerror("Error", "La librería py-ptsl no está instalada.")
            return

        try:
            with open_engine(company_name="SpotterPT", application_name="SpotterPT") as engine:
                engine.create_memory_location(name=text, comments="Creado con SpotterPT")
            self.history_list.insert(0, f"[MARCADOR] {text}")
            self.status_var.set(f"Marcador creado en Pro Tools: {text}")
        except Exception as e:
            self.status_var.set("Error al conectar con Pro Tools")
            messagebox.showerror(
                "Error de conexión PTSL",
                f"No se pudo crear el marcador.\n\nAsegúrate de tener Pro Tools abierto con una sesión activa.\n\nDetalle: {e}"
            )

    def rename_pt_clip(self):
        text = self.preview_var.get()
        if not text:
            return
        if not PTSL_AVAILABLE:
            messagebox.showerror("Error", "La librería py-ptsl no está instalada.")
            return

        try:
            with open_engine(company_name="SpotterPT", application_name="SpotterPT") as engine:
                engine.rename_selected_clip(new_name=text)
            self.history_list.insert(0, f"[CLIP] {text}")
            self.status_var.set(f"Clip renombrado en Pro Tools: {text}")
        except Exception as e:
            self.status_var.set("Error al renombrar clip en Pro Tools")
            messagebox.showerror(
                "Error de conexión PTSL",
                f"No se pudo renombrar el clip.\n\nAsegúrate de tener un clip seleccionado en Pro Tools.\n\nDetalle: {e}"
            )

    def clear_fields(self):
        self.foley_prop.set("")
        self.adr_line.set("")
        self.status_var.set("Campos limpiados")


if __name__ == "__main__":
    app = SpotterApp()
    app.mainloop()
