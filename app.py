import json
from pathlib import Path
import tkinter as tk
from tkinter import messagebox
import customtkinter as ctk

try:
    from ptsl import open_engine
    PTSL_AVAILABLE = True
except ImportError:
    PTSL_AVAILABLE = False

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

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

# Colores por categoría (color normal, hover)
CATEGORY_COLORS = {
    "FS": ("#1f6aa5", "#144870"),      # Azul
    "CLOTH": ("#2e8b57", "#1e603b"),   # Verde
    "PROP": ("#d97706", "#b45309"),    # Naranja
    "MOV": ("#7c3aed", "#5b21b6"),     # Morado
    "ADR": ("#dc2626", "#991b1b"),     # Rojo
}


class SpotterApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("SpotterPT - ADR & Foley")
        self.geometry("720x740")
        self.minsize(640, 660)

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

        # Variables de Configuración y UI
        self.cfg_category_label = tk.StringVar(value="Personajes (Foley y ADR)")
        self.cfg_new_item = tk.StringVar(value="")
        self.always_on_top_var = tk.BooleanVar(value=True)
        self.preview_var = tk.StringVar(value="")
        self.status_var = tk.StringVar(value="Listo para hacer spotting")

        self.attributes("-topmost", True)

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

    def toggle_always_on_top(self):
        state = self.always_on_top_var.get()
        self.attributes("-topmost", state)
        self.status_var.set("Ventana fija encima" if state else "Ventana normal")

    def _build_ui(self):
        # --- Barra superior ---
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=16, pady=(12, 4))

        ctk.CTkLabel(
            header,
            text="SpotterPT",
            font=ctk.CTkFont(size=20, weight="bold"),
        ).pack(side="left")

        ctk.CTkLabel(
            header,
            text="  ADR & Foley",
            font=ctk.CTkFont(size=13),
            text_color="gray70",
        ).pack(side="left", pady=(4, 0))

        ctk.CTkSwitch(
            header,
            text="Siempre encima",
            variable=self.always_on_top_var,
            command=self.toggle_always_on_top,
        ).pack(side="right")

        # --- Pestañas ---
        self.tabview = ctk.CTkTabview(self, command=self.update_preview)
        self.tabview.pack(fill="x", padx=16, pady=(4, 8))

        self.foley_tab = self.tabview.add("Foley")
        self.adr_tab = self.tabview.add("ADR")
        self.config_tab = self.tabview.add("Configuración")

        self._build_foley_tab()
        self._build_adr_tab()
        self._build_config_tab()

        # --- Vista previa ---
        self.preview_frame = ctk.CTkFrame(self, border_width=2, border_color=CATEGORY_COLORS["FS"][0])
        self.preview_frame.pack(fill="x", padx=16, pady=(4, 8))

        ctk.CTkLabel(
            self.preview_frame,
            text="VISTA PREVIA DEL CUE / MARCADOR",
            font=ctk.CTkFont(size=10, weight="bold"),
            text_color="gray70",
        ).pack(anchor="w", padx=12, pady=(6, 0))

        self.preview_entry = ctk.CTkEntry(
            self.preview_frame,
            textvariable=self.preview_var,
            font=ctk.CTkFont(size=16, weight="bold"),
            state="readonly",
            border_width=0,
            fg_color="transparent",
        )
        self.preview_entry.pack(fill="x", padx=8, pady=(0, 6))

        # --- Botones de acción ---
        actions = ctk.CTkFrame(self, fg_color="transparent")
        actions.pack(fill="x", padx=16, pady=(2, 8))

        ctk.CTkButton(
            actions, text="Crear Marcador (PT)", command=self.create_pt_marker, width=160
        ).pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            actions, text="Renombrar Clip (PT)", command=self.rename_pt_clip,
            fg_color="#374151", hover_color="#4b5563", width=150
        ).pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            actions, text="Copiar", command=self.copy_preview,
            fg_color="#374151", hover_color="#4b5563", width=90
        ).pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            actions, text="Limpiar", command=self.clear_fields,
            fg_color="transparent", border_width=1, text_color="gray80", width=80
        ).pack(side="right")

        # --- Historial ---
        hist_label = ctk.CTkLabel(
            self, text="HISTORIAL DE LA SESIÓN",
            font=ctk.CTkFont(size=11, weight="bold"), text_color="gray70"
        )
        hist_label.pack(anchor="w", padx=20, pady=(4, 2))

        self.history_box = ctk.CTkTextbox(self, height=110, font=ctk.CTkFont(family="Courier", size=12))
        self.history_box.pack(fill="both", expand=True, padx=16, pady=(0, 6))
        self.history_box.configure(state="disabled")

        # --- Barra de estado ---
        ctk.CTkLabel(
            self, textvariable=self.status_var, font=ctk.CTkFont(size=11), text_color="gray65"
        ).pack(anchor="w", padx=18, pady=(0, 8))

    def _add_quick_buttons(self, parent, label_text, var, options, allow_entry=False, color_map=None, max_cols=5):
        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(fill="x", pady=4)

        ctk.CTkLabel(row, text=label_text, width=95, anchor="w", font=ctk.CTkFont(size=12, weight="bold")).pack(
            side="left", anchor="n", pady=4
        )

        if allow_entry:
            ctk.CTkEntry(row, textvariable=var, width=115, height=28).pack(
                side="left", anchor="n", padx=(0, 8), pady=2
            )

        btn_container = ctk.CTkFrame(row, fg_color="transparent")
        btn_container.pack(side="left", fill="x", expand=True)

        for idx, opt in enumerate(options):
            r = idx // max_cols
            c = idx % max_cols
            fg, hover = color_map.get(opt, ("#2b2b2b", "#3f3f46")) if color_map else ("#2b2b2b", "#3f3f46")
            ctk.CTkButton(
                btn_container,
                text=opt,
                height=28,
                width=max(65, len(opt) * 8 + 18),
                fg_color=fg,
                hover_color=hover,
                command=lambda v=var, val=opt: v.set(val),
            ).grid(row=r, column=c, padx=3, pady=3, sticky="w")

    def _build_foley_tab(self):
        for w in self.foley_tab.winfo_children():
            w.destroy()

        self._add_quick_buttons(
            self.foley_tab, "Categoría:", self.foley_cat,
            ["FS", "CLOTH", "PROP", "MOV"], color_map=CATEGORY_COLORS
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

        adr_type_colors = {t: CATEGORY_COLORS["ADR"] for t in ["SYNC", "OFF", "EFFORT", "WALLA", "TV"]}

        self._add_quick_buttons(
            self.adr_tab, "Personaje:", self.adr_char,
            self.config_data["personajes"], allow_entry=True
        )
        self._add_quick_buttons(
            self.adr_tab, "Tipo:", self.adr_type,
            ["SYNC", "OFF", "EFFORT", "WALLA", "TV"], color_map=adr_type_colors
        )
        self._add_quick_buttons(
            self.adr_tab, "Razón:", self.adr_reason,
            self.config_data["razones_adr"], allow_entry=True
        )

        line_row = ctk.CTkFrame(self.adr_tab, fg_color="transparent")
        line_row.pack(fill="x", pady=(8, 4))
        ctk.CTkLabel(line_row, text="Línea / Nota:", width=95, anchor="w", font=ctk.CTkFont(size=12, weight="bold")).pack(side="left")
        ctk.CTkEntry(line_row, textvariable=self.adr_line, placeholder_text="Texto del diálogo o nota...").pack(
            side="left", fill="x", expand=True
        )

    def _build_config_tab(self):
        top = ctk.CTkFrame(self.config_tab, fg_color="transparent")
        top.pack(fill="x", pady=(0, 8))

        ctk.CTkLabel(top, text="Lista a editar:", font=ctk.CTkFont(weight="bold")).pack(side="left", padx=(0, 8))
        ctk.CTkOptionMenu(
            top,
            variable=self.cfg_category_label,
            values=list(CONFIG_LABELS.keys()),
            command=lambda _: self._refresh_config_list(),
            width=220,
        ).pack(side="left")

        add_row = ctk.CTkFrame(self.config_tab, fg_color="transparent")
        add_row.pack(fill="x", pady=(0, 8))

        entry = ctk.CTkEntry(add_row, textvariable=self.cfg_new_item, placeholder_text="Nuevo elemento...")
        entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
        entry.bind("<Return>", lambda e: self._add_config_item())

        ctk.CTkButton(add_row, text="+ Agregar", width=100, command=self._add_config_item).pack(side="left")

        self.cfg_scroll = ctk.CTkScrollableFrame(self.config_tab, height=130)
        self.cfg_scroll.pack(fill="both", expand=True, pady=(0, 8))

        ctk.CTkButton(
            self.config_tab, text="Restaurar valores por defecto",
            fg_color="transparent", border_width=1, text_color="gray80",
            command=self._reset_config
        ).pack(anchor="e")

        self._refresh_config_list()

    def _current_cfg_key(self):
        return CONFIG_LABELS[self.cfg_category_label.get()]

    def _refresh_config_list(self):
        for w in self.cfg_scroll.winfo_children():
            w.destroy()

        key = self._current_cfg_key()
        for item in self.config_data.get(key, []):
            row = ctk.CTkFrame(self.cfg_scroll, fg_color="transparent")
            row.pack(fill="x", pady=2)
            ctk.CTkLabel(row, text=item, anchor="w").pack(side="left", padx=6)
            ctk.CTkButton(
                row, text="✕", width=28, height=24,
                fg_color="#7f1d1d", hover_color="#991b1b",
                command=lambda val=item: self._remove_config_item(val)
            ).pack(side="right", padx=4)

    def _add_config_item(self):
        val = self.cfg_new_item.get().strip()
        if not val:
            return
        key = self._current_cfg_key()
        if val not in self.config_data[key]:
            self.config_data[key].append(val)
            self.save_config()
            self._refresh_config_list()
            self._build_foley_tab()
            self._build_adr_tab()
        self.cfg_new_item.set("")

    def _remove_config_item(self, val):
        key = self._current_cfg_key()
        if val in self.config_data[key]:
            self.config_data[key].remove(val)
            self.save_config()
            self._refresh_config_list()
            self._build_foley_tab()
            self._build_adr_tab()
            self.status_var.set(f"Eliminado: {val}")

    def _reset_config(self):
        if messagebox.askyesno("Restaurar", "¿Volver todos los botones a los valores por defecto?"):
            self.config_data = {k: list(v) for k, v in DEFAULT_CONFIG.items()}
            self.save_config()
            self._refresh_config_list()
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
        active_tab = self.tabview.get()

        if active_tab == "ADR":
            parts = [
                "ADR",
                self.adr_char.get().strip(),
                self.adr_type.get().strip(),
                self.adr_reason.get().strip(),
            ]
            base = "_".join(p for p in parts if p)
            line = self.adr_line.get().strip()
            result = f'{base} - "{line}"' if line else base
            border_col = CATEGORY_COLORS["ADR"][0]
        else:
            cat = self.foley_cat.get().strip()
            parts = [cat, self.foley_char.get().strip()]
            if cat == "FS":
                parts.extend([self.foley_surface.get().strip(), self.foley_shoe.get().strip()])
            if self.foley_prop.get().strip():
                parts.append(self.foley_prop.get().strip())
            result = "_".join(p for p in parts if p)
            border_col = CATEGORY_COLORS.get(cat, ("#1f6aa5",))[0]

        self.preview_var.set(result)
        self.preview_frame.configure(border_color=border_col)

    def _log_history(self, entry_text):
        self.history_box.configure(state="normal")
        self.history_box.insert("1.0", entry_text + "\n")
        self.history_box.configure(state="disabled")

    def copy_preview(self):
        text = self.preview_var.get()
        if not text:
            return
        self.clipboard_clear()
        self.clipboard_append(text)
        self._log_history(f"[COPIADO] {text}")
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
            self._log_history(f"[MARCADOR] {text}")
            self.status_var.set(f"Marcador creado en Pro Tools: {text}")
        except Exception as e:
            self.status_var.set("Error al conectar con Pro Tools")
            messagebox.showerror("Error PTSL", f"No se pudo crear el marcador.\n\nDetalle: {e}")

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
            self._log_history(f"[CLIP] {text}")
            self.status_var.set(f"Clip renombrado en Pro Tools: {text}")
        except Exception as e:
            self.status_var.set("Error al renombrar clip")
            messagebox.showerror("Error PTSL", f"No se pudo renombrar el clip.\n\nDetalle: {e}")

    def clear_fields(self):
        self.foley_prop.set("")
        self.adr_line.set("")
        self.status_var.set("Campos limpiados")


if __name__ == "__main__":
    app = SpotterApp()
    app.mainloop()
