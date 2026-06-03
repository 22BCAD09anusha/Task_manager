import tkinter as tk
from tkinter import ttk
from db import get_connection
from datetime import date


class CategoriesPage:
    def __init__(self, root, user_id):
        self.root = root
        self.user_id = user_id

        root.title("Categories")
        root.geometry("700x450")
        root.configure(bg="#020617")

        # ---------- TITLE ----------
        tk.Label(
            root,
            text="CATEGORIES",
            font=("Segoe UI", 20, "bold"),
            fg="#38bdf8",
            bg="#020617"
        ).pack(pady=10)

        # ---------- CATEGORY SELECT ----------
        self.category_var = tk.StringVar(value="Work")

        ttk.Combobox(
            root,
            textvariable=self.category_var,
            values=["Work", "Study", "General"],
            state="readonly",
            width=20
        ).pack(pady=10)

        ttk.Button(
            root,
            text="Load Tasks",
            command=self.load_tasks
        ).pack(pady=5)

        # ---------- TABLE ----------
        columns = ("ID", "Title", "Due Date", "Priority", "Status")

        self.tree = ttk.Treeview(
            root,
            columns=columns,
            show="headings",
            height=10
        )

        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, anchor="center", width=120)

        self.tree.pack(padx=10, pady=10, fill="both", expand=True)

    # -----------------------------------------
    def load_tasks(self):
        self.tree.delete(*self.tree.get_children())

        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT id, title, due_date, priority, status
            FROM Tasks
            WHERE user_id=? AND category=?
        """, (self.user_id, self.category_var.get()))

        for row in cur.fetchall():
            task_id, title, due, priority, status = row
            due_str = due.strftime("%Y-%m-%d") if due else ""
            self.tree.insert("", "end",
                             values=(task_id, title, due_str, priority, status))

        conn.close()
