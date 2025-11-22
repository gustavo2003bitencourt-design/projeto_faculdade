import customtkinter as ctk
from tkinter import messagebox
from windows.edit_hist_window import EditHistWindow
from windows.history_window import HistoryWindow

# --- Cores padronizadas ---
WINDOW_BG = "#F0F0F0"
LABEL_COLOR = "#7F7F7F"
INPUT_BG = "#FFFFFF"
INPUT_TEXT = "#000000"

class ViewWindow(ctk.CTkToplevel):
    def __init__(self, master, db, fid: int):
        super().__init__(master)
        self.title("Visualizar Fornecedor")
        self.geometry("500x600")
        self.resizable(False, False)
        ctk.set_appearance_mode("light")
        self.configure(bg=WINDOW_BG)

        self.db = db
        self.fid = fid

        self._build_ui()
        self.load_data()

    def _build_ui(self):
        # --- Container principal ---
        container = ctk.CTkFrame(self, corner_radius=10, fg_color=INPUT_BG)
        container.pack(fill="both", expand=True, padx=20, pady=20)

        self.labels = {}
        row = 0
        for label, key in [
            ("CNPJ","cnpj"),("Nome","nome"),("Endereço","endereco"),("Cidade","cidade"),
            ("Estado","estado"),("Telefone","telefone"),("E-mail","email"),
            ("Categoria","categoria"),("Status","status"),("Observação","observacao")
        ]:
            # Label do campo
            ctk.CTkLabel(container, text=f"{label}:", text_color=LABEL_COLOR).grid(
                row=row, column=0, sticky="w", pady=6, padx=(10,4)
            )
            
            # Label do valor (estilo input visual)
            val_frame = ctk.CTkFrame(container, fg_color=INPUT_BG, corner_radius=5, border_width=1, border_color="#C0C0C0")
            val_frame.grid(row=row, column=1, sticky="we", pady=6, padx=(0,10))
            
            val_label = ctk.CTkLabel(val_frame, text="", text_color=INPUT_TEXT, anchor="w")
            val_label.pack(fill="both", expand=True, padx=5, pady=5)
            
            self.labels[key] = val_label
            row += 1

        container.columnconfigure(1, weight=1)  # garante que o campo valor se expanda

        # --- Botões ---
        btn_frame = ctk.CTkFrame(container, corner_radius=10, fg_color=INPUT_BG)  # <- cor branca
        btn_frame.grid(row=row, column=0, columnspan=2, pady=15)
        ctk.CTkButton(btn_frame, text="Histórico", command=self.open_history, width=120).pack(side="left", padx=10)
        ctk.CTkButton(btn_frame, text="Fechar", command=self.destroy, width=120).pack(side="left", padx=10)


    def load_data(self):
        data = self.db.get_fornecedor(self.fid)
        if not data:
            messagebox.showerror("Erro", "Fornecedor não encontrado.")
            self.destroy()
            return
        for k, lbl in self.labels.items():
            lbl.configure(text=data.get(k,""))

    def open_history(self):
        HistoryWindow(self, self.db, self.fid)
