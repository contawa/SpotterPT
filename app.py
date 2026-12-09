import json
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox

try:
    from ptsl import open_engine
    PTSL_AVAILABLE = True
except ImportError:
    PTSL_AVAILABLE = False

CONFIG_PATH = Path.home() / ".spotterpt_config.json"

DEFAULT_CONFIG = {
    "personajes": ["PROTA", "SEC", "EXTRA", "MULTI", "OFF"],
    "superficies": ["Concreto", "Madera", "Tierra", "Grava", "Metal", "Agua"],
    "suelas": ["Tenis", "Botas", "Tacones", "Cuero", "Descalzo"],
    "props": ["Puerta", "Vaso", "Llaves", "Celular", "Silla"],
    "razones_adr": ["Ruido", "Diccion", "Guion", "Tecnico", "Tono"],
}

CONFIG_LABELS = {
    "Personajes (Foley y ADR)": "personajes",
    "Superficies (Foley)": "superficies",
    "Suelas (Foley)": "suelas",
    "Props / Notas (Foley)": "props",
    "Razones (ADR)": "razones_adr",
}


class SpotterApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("SpotterPT - ADR & Foley")
        self.geometry("680x700")
        self.minsize(600, 620)

        self.config_data = self.load_config()

        # Variables de Foley
        self.foley_cat = tk.StringVar(value="FS")
        self.foley_char = tk.StringVar(value=self._first("personajes", "PROTA"))
        self.foley_surface = tk.StringVar(value=self._first("superficies", "Concreto"))
        self.foley_shoe = tk.StringVar(value=self._first("suelas", "Tenis"))
        self.foley_prop = tk.StringVar(value="")

        # Variables de ADR
        self.adr_char = tk.StringVar(value=self._first("personajes", "PROTA"))
        self.adr_type = tk.StringVar(value="SYNC")
        self.adr_reason = tk.StringVar(value=self._first("razones_adr", "Ruido"))
        self.adr_line = tk.StringVar(value="")

        # Variables de Configuración
        self.cfg_category_label = tk.StringVar(value="Personajes (Foley y ADR)")
        self.cfg_new_item = tk.StringVar(value="")

        # Vista previa y estado
        self.preview_var = tk.StringVar(value="")
        self.status_var = tk.StringVar(value=f"Config cargada: {CONFIG_PATH.name}")

        self._build_ui()
        self._bind_updates()
        self.update_preview()

    def _first(self, key, fallback):
        items = self.config_data.get(key, [])
        return items[0] if items else fallback

    def load_config(self):
        if CONFIG_PATH.exists():
            try:
                with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                    data = json.load(f)
                merged = DEFAULT_CONFIG.copy()
                for k in DEFAULT_CONFIG:
                    if k in data and isinstance(data[k], list):
                        merged[k] = data[k]
                return merged
            except Exception:
                pass
        return {k: list(v) for k, v in DEFAULT_CONFIG.items()}

    def save_config(self):
        try:
            with open(CONFIG_PATH, "w", encoding="utf-8") as f:
                json.dump(self.config_data, f, ensure_ascii=False, indent=2)
            self.status_var.set("Configuración guardada")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo guardar la configuración:\n{e}")

    def _build_ui(self):
        main = ttk.Frame(self, padding=12)
        main.pack(fill="both", expand=True)

        # Pestañas Foley / ADR / Configuración
        self.notebook = ttk.Notebook(main)
        self.notebook.pack(fill="x", expand=False)
        self.notebook.bind("<<NotebookTabChanged>>", lambda e: self.update_preview())

        self.foley_tab = ttk.Frame(self.notebook, padding=10)
        self.adr_tab = ttk.Frame(self.notebook, padding=10)
        self.config_tab = ttk.Frame(self.notebook, padding=10)

        self.notebook.add(self.foley_tab, text="  Foley  ")
        self.notebook.add(self.adr_tab, text="  ADR  ")
        self.notebook.add(self.config_tab, text="  Configuración  ")

        self._build_foley_tab()
        self._build_adr_tab()
        self._build_config_tab()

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

    def _add_quick_buttons(self, parent, label_text, var, options, allow_entry=False, max_cols=5):
        row = ttk.Frame(parent)
        row.pack(fill="x", pady=4)

        ttk.Label(row, text=label_text, width=12, anchor="nw").pack(side="left", pady=3)

        if allow_entry:
            ttk.Entry(row, textvariable=var, width=14).pack(side="left", anchor="n", padx=(0, 8), pady=2)

        btn_container = ttk.Frame(row)
        btn_container.pack(side="left", fill="x", expand=True)

        for idx, opt in enumerate(options):
            r = idx // max_cols
            c = idx % max_cols
            ttk.Button(
                btn_container,
                text=opt,
                width=max(7, len(opt) + 1),
                command=lambda v=var, val=opt: v.set(val),
            ).grid(row=r, column=c, padx=2, pady=2, sticky="w")

    def _build_foley_tab(self):
        for w in self.foley_tab.winfo_children():
            w.destroy()

        self._add_quick_buttons(
            self.foley_tab, "Categoría:", self.foley_cat,
            ["FS", "CLOTH", "PROP", "MOV"]
        )
        self._add_quick_buttons(
            self.foley_tab, "Personaje:", self.foley_char,
            self.config_data["personajes"], allow_entry=True
        )
        self._add_quick_buttons(
            self.foley_tab, "Superficie:", self.foley_surface,
            self.config_data["superficies"], allow_entry=True
        )
        self._add_quick_buttons(
            self.foley_tab, "Suela:", self.foley_shoe,
            self.config_data["suelas"], allow_entry=True
        )
        self._add_quick_buttons(
            self.foley_tab, "Prop / Nota:", self.foley_prop,
            self.config_data["props"], allow_entry=True
        )

    def _build_adr_tab(self):
        for w in self.adr_tab.winfo_children():
            w.destroy()

        self._add_quick_buttons(
            self.adr_tab, "Personaje:", self.adr_char,
            self.config_data["personajes"], allow_entry=True
        )
        self._add_quick_buttons(
            self.adr_tab, "Tipo:", self.adr_type,
            ["SYNC", "OFF", "EFFORT", "WALLA", "TV"]
        )
        self._add_quick_buttons(
            self.adr_tab, "Razón:", self.adr_reason,
            self.config_data["razones_adr"], allow_entry=True
        )

        line_row = ttk.Frame(self.adr_tab)
        line_row.pack(fill="x", pady=(8, 4))
        ttk.Label(line_row, text="Línea / Nota:", width=12, anchor="w").pack(side="left")
        ttk.Entry(line_row, textvariable=self.adr_line).pack(side="left", fill="x", expand=True)

    def _build_config_tab(self):
        top = ttk.Frame(self.config_tab)
        top.pack(fill="x", pady=(0, 8))

        ttk.Label(top, text="Lista a editar:").pack(side="left", padx=(0, 8))
        combo = ttk.Combobox(
            top,
            textvariable=self.cfg_category_label,
            values=list(CONFIG_LABELS.keys()),
            state="readonly",
            width=26,
        )
        combo.pack(side="left")
        combo.bind("<<ComboboxSelected>>", lambda e: self._refresh_config_listbox())

        # Agregar nuevo elemento
        add_row = ttk.Frame(self.config_tab)
        add_row.pack(fill="x", pady=(0, 8))

        entry = ttk.Entry(add_row, textvariable=self.cfg_new_item)
        entry.pack(side="left", fill="x", expand=True, padx=(0, 6))
        entry.bind("<Return>", lambda e: self._add_config_item())

        ttk.Button(add_row, text="+ Agregar", command=self._add_config_item).pack(side="left")

        # Lista actual
        list_frame = ttk.Frame(self.config_tab)
        list_frame.pack(fill="both", expand=True)

        self.cfg_listbox = tk.Listbox(list_frame, height=7, font=("Helvetica", 11))
        self.cfg_listbox.pack(side="left", fill="both", expand=True)

        sb = ttk.Scrollbar(list_frame, orient="vertical", command=self.cfg_listbox.yview)
        sb.pack(side="right", fill="y")
        self.cfg_listbox.config(yscrollcommand=sb.set)

        # Botones de borrar / restaurar
        bottom = ttk.Frame(self.config_tab)
        bottom.pack(fill="x", pady=(8, 0))

        ttk.Button(bottom, text="Eliminar seleccionado", command=self._remove_config_item).pack(side="left")
        ttk.Button(bottom, text="Restaurar por defecto", command=self._reset_config).pack(side="right")

        self._refresh_config_listbox()

    def _current_cfg_key(self):
        return CONFIG_LABELS[self.cfg_category_label.get()]

    def _refresh_config_listbox(self):
        self.cfg_listbox.delete(0, tk.END)
        key = self._current_cfg_key()
        for item in self.config_data.get(key, []):
            self.cfg_listbox.insert(tk.END, item)

    def _add_config_item(self):
        val = self.cfg_new_item.get().strip()
        if not val:
            return
        key = self._current_cfg_key()
        if val not in self.config_data[key]:
            self.config_data[key].append(val)
            self.save_config()
            self._refresh_config_listbox()
            self._build_foley_tab()
            self._build_adr_tab()
        self.cfg_new_item.set("")

    def _remove_config_item(self):
        sel = self.cfg_listbox.curselection()
        if not sel:
            return
        key = self._current_cfg_key()
        idx = sel[0]
        removed = self.config_data[key].pop(idx)
        self.save_config()
        self._refresh_config_listbox()
        self._build_foley_tab()
        self._build_adr_tab()
        self.status_var.set(f"Eliminado: {removed}")

    def _reset_config(self):
        if messagebox.askyesno("Restaurar", "¿Volver todos los botones a los valores por defecto?"):
            self.config_data = {k: list(v) for k, v in DEFAULT_CONFIG.items()}
            self.save_config()
            self._refresh_config_listbox()
            self._build_foley_tab()
            self._build_adr_tab()

    def _bind_updates(self):
        for var in (
            self.foley_cat, self.foley_char, self.foley_surface,
            self.foley_shoe, self.foley_prop,
            self.adr_char, self.adr_type, self.adr_reason, self.adr_line,
        ):
            var.trace_add("write", lambda *args: self.update_preview())

    def update_preview(self):
        active_tab = self.notebook.index(self.notebook.select())

        if active_tab == 1:  # ADR
            parts = [
                "ADR",
                self.adr_char.get().strip(),
                self.adr_type.get().strip(),
                self.adr_reason.get().strip(),
            ]
            base = "_".join(p for p in parts if p)
            line = self.adr_line.get().strip()
            result = f'{base} - "{line}"' if line else base
        else:  # Foley (o Config)
            parts = [
                self.foley_cat.get().strip(),
                self.foley_char.get().strip(),
            ]
            if self.foley_cat.get() == "FS":
                parts.extend([self.foley_surface.get().strip(), self.foley_shoe.get().strip()])
            if self.foley_prop.get().strip():
                parts.append(self.foley_prop.get().strip())
            result = "_".join(p for p in parts if p)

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
