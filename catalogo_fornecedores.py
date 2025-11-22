from app import App
from tkinter import ttk

if __name__ == "__main__":
    app = App()
    try:
        style = ttk.Style(app)
        if "clam" in style.theme_names():
            style.theme_use("clam")
    except Exception:
        pass
    app.mainloop()