from dataclasses import dataclass
import tkinter as tk

@dataclass
class Field:
    label: str
    var: tk.StringVar
