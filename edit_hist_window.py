import customtkinter as ctk
from tkinter import messagebox
from typing import Callable, Dict, Any

# ---------------- Cores ----------------
WINDOW_BG = "#F0F0F0"   # mesmo fundo da tela principal
FORM_BG = "#FFFFFF"     # fundo da box
BTN_COLOR = "#1E5CB3"
BTN_HOVER = "#3A7BD5"
LABEL_COLOR = "#000000"  # labels pretas
ENTRY_TEXT_COLOR = "#000000"
ENTRY_BG_COLOR = "#FFFFFF"

class EditHistWindow(ctk.CTkToplevel):
    def __init__(self, master, db, fid: int, hid: int | None = None, on_saved: Callable | None = None):
        super().__init__(master)
        self.title("Editar Histórico")
        self.db = db
        self.fid = fid
        self.hid = hid
        self.on_saved = on_saved
        self.configure(bg=WINDOW_BG)
        self._build_ui()
        if hid:
            self.load_data()

    def _build_ui(self):
        # Container da janela
        container = ctk.CTkFrame(self, fg_color=WINDOW_BG, corner_radius=0)
        container.pack(fill="both", expand=True, padx=10, pady=10)

        # Formulário (box branca)
        form = ctk.CTkFrame(container, fg_color=FORM_BG, corner_radius=10)
        form.pack(fill="x", padx=10, pady=10)

        # Variáveis
        self.var_data = ctk.StringVar()
        self.var_desc = ctk.StringVar()
        self.var_valor = ctk.StringVar()

        # Labels e Entrys
        ctk.CTkLabel(form, text="Data (YYYY-MM-DD)", text_color=LABEL_COLOR).grid(row=0, column=0, sticky="w", padx=10, pady=6)
        ctk.CTkEntry(form, textvariable=self.var_data, fg_color=ENTRY_BG_COLOR, text_color=ENTRY_TEXT_COLOR).grid(row=0, column=1, pady=6, padx=10)

        ctk.CTkLabel(form, text="Descrição", text_color=LABEL_COLOR).grid(row=1, column=0, sticky="w", padx=10, pady=6)
        ctk.CTkEntry(form, textvariable=self.var_desc, width=300, fg_color=ENTRY_BG_COLOR, text_color=ENTRY_TEXT_COLOR).grid(row=1, column=1, pady=6, padx=10)

        ctk.CTkLabel(form, text="Valor", text_color=LABEL_COLOR).grid(row=2, column=0, sticky="w", padx=10, pady=6)
        ctk.CTkEntry(form, textvariable=self.var_valor, width=150, fg_color=ENTRY_BG_COLOR, text_color=ENTRY_TEXT_COLOR).grid(row=2, column=1, pady=6, padx=10)

        # Botões
        btn_frame = ctk.CTkFrame(container, fg_color=WINDOW_BG, corner_radius=0)
        btn_frame.pack(pady=10)

        ctk.CTkButton(btn_frame, text="Salvar", fg_color=BTN_COLOR, hover_color=BTN_HOVER, text_color="white", corner_radius=12, width=120, command=self.save).pack(side="left", padx=10)
        ctk.CTkButton(btn_frame, text="Cancelar", fg_color=BTN_COLOR, hover_color=BTN_HOVER, text_color="white", corner_radius=12, width=120, command=self.destroy).pack(side="left", padx=10)

    def load_data(self):
        data = self.db.conn.execute("SELECT data, descricao, valor FROM historico WHERE id=?", (self.hid,)).fetchone()
        if data:
            self.var_data.set(data[0])
            self.var_desc.set(data[1])
            self.var_valor.set(str(data[2]))

    def save(self):
        try:
            d = {
                "data": self.var_data.get().strip(),
                "descricao": self.var_desc.get().strip(),
                "valor": self.var_valor.get().strip(),
            }
            if self.hid:
                self.db.update_hist(self.hid, d)
            else:
                self.db.insert_hist(self.fid, d)
            if self.on_saved:
                self.on_saved()
            self.destroy()
        except Exception as e:
            messagebox.showerror("Erro", f"Não foi possível salvar: {e}")
