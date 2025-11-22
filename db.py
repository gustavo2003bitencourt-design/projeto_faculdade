import os
import sqlite3
from typing import Dict, Any, List, Tuple

DB_PATH = os.path.join(os.path.dirname(__file__), "fornecedores.db")

class DB:
    def __init__(self, path: str = DB_PATH):
        self.path = path
        self.conn = sqlite3.connect(self.path)
        self.conn.execute("PRAGMA foreign_keys = ON;")
        self._create()

    def _create(self):
        cur = self.conn.cursor()
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS fornecedores (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                cnpj TEXT NOT NULL,
                nome TEXT NOT NULL,
                endereco TEXT,
                cidade TEXT,
                estado TEXT,
                telefone TEXT,
                email TEXT,
                categoria TEXT,
                status TEXT,
                observacao TEXT
            );
            """
        )
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS historico (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                id_fornecedor INTEGER NOT NULL,
                data TEXT,
                descricao TEXT,
                valor REAL,
                FOREIGN KEY(id_fornecedor) REFERENCES fornecedores(id) ON DELETE CASCADE
            );
            """
        )
        self.conn.commit()

    # --------- Fornecedores ---------
    def insert_fornecedor(self, data: Dict[str, Any]) -> int:
        cols = (
            "cnpj","nome","endereco","cidade","estado","telefone","email","categoria","status","observacao"
        )
        values = tuple(data.get(c, "").strip() for c in cols)
        cur = self.conn.cursor()
        cur.execute(
            f"INSERT INTO fornecedores ({','.join(cols)}) VALUES ({','.join(['?']*len(cols))})",
            values,
        )
        self.conn.commit()
        return cur.lastrowid

    def update_fornecedor(self, fid: int, data: Dict[str, Any]):
        cols = (
            "cnpj","nome","endereco","cidade","estado","telefone","email","categoria","status","observacao"
        )
        sets = ",".join([f"{c}=?" for c in cols])
        values = tuple(data.get(c, "") for c in cols) + (fid,)
        self.conn.execute(f"UPDATE fornecedores SET {sets} WHERE id=?", values)
        self.conn.commit()

    def delete_fornecedor(self, fid: int):
        self.conn.execute("DELETE FROM fornecedores WHERE id=?", (fid,))
        self.conn.commit()

    def get_fornecedor(self, fid: int) -> Dict[str, Any]:
        cur = self.conn.cursor()
        cur.execute("SELECT * FROM fornecedores WHERE id=?", (fid,))
        row = cur.fetchone()
        if not row:
            return {}
        cols = [c[1] for c in cur.execute("PRAGMA table_info(fornecedores)")]
        return dict(zip(cols, row))

    def search_fornecedores(self, filters: Dict[str, str]) -> List[Tuple]:
        where = []
        params: List[Any] = []
        for k, v in filters.items():
            if v.strip():
                where.append(f"{k} LIKE ?")
                params.append(f"%{v.strip()}%")
        sql = "SELECT id, cnpj, nome, endereco, cidade, estado, telefone, email, categoria, status FROM fornecedores"
        if where:
            sql += " WHERE " + " AND ".join(where)
        sql += " ORDER BY nome COLLATE NOCASE"
        cur = self.conn.cursor()
        cur.execute(sql, params)
        return cur.fetchall()

    # --------- Histórico ---------
    def list_historico(self, fid: int) -> List[Tuple]:
        cur = self.conn.cursor()
        cur.execute(
            "SELECT id, data, descricao, valor FROM historico WHERE id_fornecedor=? ORDER BY date(data)",
            (fid,),
        )
        return cur.fetchall()

    def insert_hist(self, fid: int, data: Dict[str, Any]) -> int:
        cur = self.conn.cursor()
        cur.execute(
            "INSERT INTO historico (id_fornecedor, data, descricao, valor) VALUES (?,?,?,?)",
            (fid, data.get("data", ""), data.get("descricao", ""), float(data.get("valor") or 0)),
        )
        self.conn.commit()
        return cur.lastrowid

    def update_hist(self, hid: int, data: Dict[str, Any]):
        self.conn.execute(
            "UPDATE historico SET data=?, descricao=?, valor=? WHERE id=?",
            (data.get("data",""), data.get("descricao",""), float(data.get("valor") or 0), hid),
        )
        self.conn.commit()

    def delete_hist(self, hid: int):
        self.conn.execute("DELETE FROM historico WHERE id=?", (hid,))
        self.conn.commit()
