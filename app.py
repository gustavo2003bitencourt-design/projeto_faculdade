import customtkinter as ctk
from tkinter import ttk, messagebox
from typing import Dict, List, Tuple
from db import DB
from utils.fields import Field
from windows.edit_window import EditWindow
from windows.view_window import ViewWindow

# ---------------- Config cores ----------------
BAR_COLOR = "#0A3D91"      # azul escuro da barra lateral
BTN_COLOR = "#1E5CB3"      # azul dos botões
BTN_HOVER = "#3A7BD5"      # azul hover
WINDOW_BG = "#F0F0F0"      # fundo principal
LABEL_COLOR = "#7F7F7F"    # cor dos labels (cinza claro)
INPUT_BG = "#FFFFFF"        # fundo dos inputs
INPUT_TEXT = "#000000"      # texto dos inputs

# ---------------- Aplicativo ----------------
class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Catálogo de Fornecedores")
        self.geometry("1200x700")
        self.minsize(1100, 600)
        self.configure(bg=WINDOW_BG)
        ctk.set_appearance_mode("light")  # garante fundo claro
        self.db = DB()
        self._build_ui()
        self.populate_table()

    def _build_ui(self):
        # --- Barra lateral ---
        sidebar = ctk.CTkFrame(self, width=180, fg_color=BAR_COLOR, corner_radius=0)
        sidebar.pack(side="left", fill="y")

        self.buttons = {}
        btn_texts = [
            ("Adicionar", self.add_item),
            ("Editar", self.edit_selected),
            ("Deletar", self.delete_selected),
            ("Procurar", self.search),
            ("Reset", self.reset_filters),
            ("Visualizar", self.view_selected)
        ]
        for t, cmd in btn_texts:
            btn = ctk.CTkButton(
                sidebar,
                text=t,
                fg_color=BTN_COLOR,
                hover_color=BTN_HOVER,
                text_color="white",     # Letras brancas
                corner_radius=12,
                width=150,
                command=cmd
            )
            btn.pack(pady=10, padx=15)
            self.buttons[t] = btn

        # --- Container principal ---
        container = ctk.CTkFrame(self, fg_color=WINDOW_BG, corner_radius=0)
        container.pack(side="left", fill="both", expand=True, padx=10, pady=10)

        # --- Formulário ---
        form = ctk.CTkFrame(container, corner_radius=10, fg_color=INPUT_BG)
        form.pack(fill="x", pady=(0,10))

        self.fields: Dict[str, Field] = {}
        def add_field(row: int, col: int, key: str, label: str, width=30):
            var = ctk.StringVar()
            lbl = ctk.CTkLabel(form, text=label, anchor="w", text_color=LABEL_COLOR)
            lbl.grid(row=row, column=col*2, sticky="w", padx=(10,4), pady=6)
            e = ctk.CTkEntry(form, textvariable=var, width=width*10, fg_color=INPUT_BG, text_color=INPUT_TEXT, corner_radius=5)
            e.grid(row=row, column=col*2+1, sticky="we", padx=(0,10), pady=6)
            self.fields[key] = Field(label, var)

        form.columnconfigure(1, weight=1)
        form.columnconfigure(3, weight=1)

        add_field(0,0,"cnpj","CNPJ")
        add_field(0,1,"nome","Nome")
        add_field(1,0,"endereco","Endereço")
        add_field(1,1,"cidade","Cidade")
        add_field(2,0,"estado","Estado")
        add_field(2,1,"telefone","Telefone")
        add_field(3,0,"email","E-mail")
        add_field(3,1,"categoria","Categoria")
        add_field(4,0,"status","Status")

        # --- Observação com borda arredondada ---
        # Label
        ctk.CTkLabel(form, text="Observação", anchor="w", text_color=LABEL_COLOR).grid(
            row=5, column=0, sticky="w", padx=(10,4), pady=6
        )

        # Textbox igual aos outros inputs
        self.obs_txt = ctk.CTkTextbox(
            form,
            height=60,
            fg_color=INPUT_BG,
            text_color=INPUT_TEXT,
            corner_radius=5,
            border_width=2,        # mesma espessura que os CTkEntry
            border_color="#D9D9D9" # mesma cor de borda que os outros inputs
        )
        self.obs_txt.grid(row=5, column=1, columnspan=3, sticky="we", padx=(0,10), pady=6)


        # --- Treeview ---
        table_frame = ctk.CTkFrame(container, fg_color=INPUT_BG, corner_radius=10)
        table_frame.pack(fill="both", expand=True)

        cols = ("id","cnpj","nome","endereco","cidade","estado","telefone","email","categoria","status")
        self.tree = ttk.Treeview(table_frame, columns=cols, show="headings")
        for c in cols:
            self.tree.heading(c, text=c.upper())
            self.tree.column(c, width=120 if c not in ("id","endereco","email") else 80)
        self.tree.column("endereco", width=220)
        self.tree.column("email", width=200)
        self.tree.column("id", width=50, anchor="center")

        vsb = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(table_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscroll=vsb.set, xscroll=hsb.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        table_frame.rowconfigure(0, weight=1)
        table_frame.columnconfigure(0, weight=1)

    # --------- Funções CRUD e utilidades ---------
    def _collect_form_data(self) -> Dict[str, str]:
        data = {k: f.var.get().strip() for k, f in self.fields.items()}
        data["observacao"] = self.obs_txt.get("0.0", "end-1c").strip()
        return data

    def reset_filters(self):
        for f in self.fields.values():
            f.var.set("")
        self.obs_txt.delete("0.0","end")
        self.populate_table()

    def populate_table(self, rows: List[Tuple] | None = None):
        for i in self.tree.get_children():
            self.tree.delete(i)
        if rows is None:
            rows = self.db.search_fornecedores({})
        for r in rows:
            self.tree.insert("", "end", values=r)

    def add_item(self):
        data = self._collect_form_data()
        if not data.get("cnpj") or not data.get("nome"):
            messagebox.showwarning("Campos obrigatórios", "CNPJ e Nome são obrigatórios.")
            return
        try:
            self.db.insert_fornecedor(data)
            self.populate_table()
            messagebox.showinfo("Sucesso", "Fornecedor adicionado.")
        except Exception as e:
            messagebox.showerror("Erro", f"Não foi possível adicionar: {e}")

    def get_selected_id(self) -> int | None:
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Seleção", "Selecione um fornecedor na lista.")
            return None
        return int(self.tree.item(sel[0], "values")[0])

    def edit_selected(self):
        fid = self.get_selected_id()
        if fid:
            EditWindow(self, self.db, fid, on_saved=lambda: self.populate_table())

    def delete_selected(self):
        fid = self.get_selected_id()
        if fid and messagebox.askyesno("Confirmar", "Deletar este fornecedor e TODO o histórico?"):
            try:
                self.db.delete_fornecedor(fid)
                self.populate_table()
            except Exception as e:
                messagebox.showerror("Erro", f"Falha ao deletar: {e}")

    def search(self):
        filters = {k: f.var.get() for k, f in self.fields.items() if k != "observacao"}
        rows = self.db.search_fornecedores(filters)
        self.populate_table(rows)

    def view_selected(self):
        fid = self.get_selected_id()
        if fid:
            ViewWindow(self, self.db, fid)


if __name__ == "__main__":
    app = App()
    app.mainloop()
