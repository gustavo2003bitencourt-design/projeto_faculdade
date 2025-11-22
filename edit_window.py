import customtkinter as ctk
from tkinter import messagebox
from typing import Dict, Any

# cores consistentes
BTN_COLOR = "#1E5CB3"
BTN_HOVER = "#3A7BD5"
WINDOW_BG = "#F0F0F0"  # fundo externo da janela
FORM_BG = "#FFFFFF"     # fundo da box

class EditWindow(ctk.CTkToplevel):
    def __init__(self, master, db, fid: int, on_saved=None):
        super().__init__(master)
        self.db = db
        self.fid = fid
        self.on_saved = on_saved
        self.title("Editar Fornecedor")
        self.geometry("500x600")
        self.resizable(False, False)
        self.configure(bg=WINDOW_BG)
        self._build_ui()
        self.load_data()

    def _build_ui(self):
        container = ctk.CTkFrame(self, fg_color=FORM_BG, corner_radius=10)
        container.pack(fill="both", expand=True, padx=20, pady=20)

        self.vars: Dict[str, ctk.StringVar] = {}
        row = 0
        fields = [
            ("CNPJ","cnpj"),("Nome","nome"),("Endereço","endereco"),
            ("Cidade","cidade"),("Estado","estado"),("Telefone","telefone"),
            ("E-mail","email"),("Categoria","categoria"),("Status","status")
        ]
        for label, key in fields:
            ctk.CTkLabel(container, text=f"{label}:", text_color="black").grid(row=row, column=0, sticky="w", pady=6)
            var = ctk.StringVar()
            entry = ctk.CTkEntry(container, textvariable=var, width=300, fg_color=FORM_BG, text_color="black", placeholder_text_color="#888888")
            entry.grid(row=row, column=1, pady=6)
            self.vars[key] = var
            row += 1

        # Observação
        ctk.CTkLabel(container, text="Observação:", text_color="black").grid(row=row, column=0, sticky="nw", pady=6)
        self.txt_obs = ctk.CTkTextbox(container, width=300, height=100, fg_color=FORM_BG, text_color="black")
        self.txt_obs.grid(row=row, column=1, pady=6)
        row += 1

        # Botões
        btn_frame = ctk.CTkFrame(container, fg_color=FORM_BG, corner_radius=0)
        btn_frame.grid(row=row, column=0, columnspan=2, pady=15)
        ctk.CTkButton(btn_frame, text="Salvar", fg_color=BTN_COLOR, hover_color=BTN_HOVER, text_color="white", corner_radius=12, width=120, command=self.save).pack(side="left", padx=10)
        ctk.CTkButton(btn_frame, text="Cancelar", fg_color=BTN_COLOR, hover_color=BTN_HOVER, text_color="white", corner_radius=12, width=120, command=self.destroy).pack(side="left", padx=10)

    def load_data(self):
        data: Dict[str, Any] = self.db.get_fornecedor(self.fid)
        if not data:
            messagebox.showerror("Erro", "Fornecedor não encontrado.")
            self.destroy()
            return
        for k, var in self.vars.items():
            var.set(data.get(k,""))
        self.txt_obs.delete("0.0","end")
        self.txt_obs.insert("0.0", data.get("observacao",""))

    def save(self):
        try:
            d = {k: v.get().strip() for k,v in self.vars.items()}
            d["observacao"] = self.txt_obs.get("0.0","end").strip()
            self.db.update_fornecedor(self.fid, d)
            if self.on_saved:
                self.on_saved()
            messagebox.showinfo("Sucesso", "Fornecedor atualizado com sucesso.")
            self.destroy()
        except Exception as e:
            messagebox.showerror("Erro", f"Falha ao salvar: {e}")
