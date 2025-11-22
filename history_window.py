import customtkinter as ctk
from tkinter import ttk, messagebox
from windows.edit_hist_window import EditHistWindow
from db import DB

BTN_COLOR = "#1E5CB3"
BTN_HOVER = "#3A7BD5"

class HistoryWindow(ctk.CTkToplevel):
    def __init__(self, master, db: DB, fid: int):
        super().__init__(master)
        self.title("Histórico do Fornecedor")
        self.geometry("600x400")
        self.db = db
        self.fid = fid
        self._build_ui()
        self.populate_table()

    def _build_ui(self):
        container = ctk.CTkFrame(self, fg_color="#FFFFFF", corner_radius=10)
        container.pack(fill="both", expand=True, padx=10, pady=10)

        # --- Treeview ---
        cols = ("id","data","descricao","valor")
        self.tree = ttk.Treeview(container, columns=cols, show="headings")
        for c in cols:
            self.tree.heading(c, text=c.upper())
            self.tree.column(c, width=150)
        self.tree.column("id", width=50, anchor="center")

        vsb = ttk.Scrollbar(container, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(container, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscroll=vsb.set, xscroll=hsb.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        container.rowconfigure(0, weight=1)
        container.columnconfigure(0, weight=1)

        # --- Botões ---
        btn_frame = ctk.CTkFrame(self, fg_color="#F0F0F0", corner_radius=0)
        btn_frame.pack(fill="x", padx=10, pady=(5,10))
        self.btn_add = ctk.CTkButton(btn_frame, text="Adicionar", fg_color=BTN_COLOR, hover_color=BTN_HOVER,
                                     text_color="white", corner_radius=12, command=self.add_hist)
        self.btn_edit = ctk.CTkButton(btn_frame, text="Editar", fg_color=BTN_COLOR, hover_color=BTN_HOVER,
                                      text_color="white", corner_radius=12, command=self.edit_hist)
        self.btn_del = ctk.CTkButton(btn_frame, text="Deletar", fg_color=BTN_COLOR, hover_color=BTN_HOVER,
                                     text_color="white", corner_radius=12, command=self.del_hist)
        self.btn_add.pack(side="left", padx=5, pady=5)
        self.btn_edit.pack(side="left", padx=5, pady=5)
        self.btn_del.pack(side="left", padx=5, pady=5)

    def populate_table(self):
        for i in self.tree.get_children():
            self.tree.delete(i)
        rows = self.db.list_historico(self.fid)
        for r in rows:
            self.tree.insert("", "end", values=r)

    def get_selected_id(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Seleção", "Selecione um item do histórico.")
            return None
        return int(self.tree.item(sel[0], "values")[0])

    def add_hist(self):
        EditHistWindow(self, self.db, self.fid, on_saved=self.populate_table)

    def edit_hist(self):
        hid = self.get_selected_id()
        if hid:
            EditHistWindow(self, self.db, self.fid, hid, on_saved=self.populate_table)

    def del_hist(self):
        hid = self.get_selected_id()
        if hid and messagebox.askyesno("Confirmar", "Deletar este registro?"):
            self.db.delete_hist(hid)
            self.populate_table()
            messagebox.showinfo("Sucesso", "Registro deletado.")