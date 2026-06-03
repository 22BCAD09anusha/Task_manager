import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
from datetime import date
from db import get_connection
from profile import ProfilePage
from categories import CategoriesPage
from progress import open_progress
from reports import open_reports
from reminders import open_reminders

def open_task_manager(user_id):

    root = tk.Tk()
    root.title("MY TASKS")
    root.geometry("1100x650")
    root.configure(bg="#38bdf8")

    # ================= VARIABLES =================
    id_var = tk.StringVar()
    title_var = tk.StringVar()
    desc_var = tk.StringVar()
    due_var = tk.StringVar()
    priority_var = tk.StringVar(value="Medium")
    category_var = tk.StringVar(value="General")
    status_var = tk.StringVar(value="Pending")

    # ================= STYLES =================
    style = ttk.Style()
    style.theme_use("clam")

    style.configure(
        "Treeview",
        background="#020617",
        foreground="white",
        fieldbackground="#020617",
        rowheight=28,
        font=("Segoe UI", 10)
    )
    style.configure(
        "Treeview.Heading",
        background="#020617",
        foreground="#38bdf8",
        font=("Segoe UI", 11, "bold")
    )

    # ================= LOGOUT FUNCTION =================
    def logout():
        root.destroy()
        import auth_app
        auth_app.open_login()

    def open_profile(user_id):
        ProfilePage(tk.Toplevel(), user_id)

    # ================= NAV BAR =================
    nav_visible = False

    nav_bar = tk.Frame(root, bg="#020617", width=220, height=650)
    nav_bar.place(x=-220, y=0)

    def toggle_nav():
        nonlocal nav_visible
        if nav_visible:
            nav_bar.place(x=-220, y=0)
        else:
            nav_bar.place(x=0, y=0)
        nav_visible = not nav_visible

    def nav_button(text, command=None):
        return tk.Button(
            nav_bar,
            text=text,
            bg="#020617",
            fg="white",
            font=("Segoe UI", 11),
            relief="flat",
            anchor="w",
            padx=20,
            pady=10,
            command=command
        )

    tk.Label(
        nav_bar,
        text="MENU",
        bg="#020617",
        fg="#38bdf8",
        font=("Segoe UI", 14, "bold")
    ).pack(pady=20)

    nav_button("👤  Profile", command=lambda: open_profile(user_id)).pack(fill="x")
    nav_button("📂  Categories", command=lambda: CategoriesPage(tk.Toplevel(), user_id)).pack(fill="x")
    nav_button("📊  Progress", command=lambda: open_progress(user_id)).pack(fill="x")
    nav_button("🔔  Reminders", command=lambda: open_reminders(user_id)).pack(fill="x")
    nav_button("📑  Reports", command=lambda: open_reports(user_id)).pack(fill="x")

    ttk.Separator(nav_bar, orient="horizontal").pack(fill="x", pady=15)
    nav_button("🚪  Logout", command=logout).pack(fill="x")

    # ================= HEADER =================
    header = tk.Frame(root, bg="#0b1220", height=60)
    header.pack(fill="x")

    tk.Button(
        header,
        text="☰",
        bg="#0b1220",
        fg="white",
        font=("Segoe UI", 18),
        relief="flat",
        command=toggle_nav
    ).pack(side="left", padx=15)

    tk.Label(
        header,
        text="My Tasks",
        bg="#0b1220",
        fg="white",
        font=("Segoe UI", 22, "bold")
    ).pack(pady=5)

    # ================= FUNCTIONS =================
    def load_tasks():
        tree.delete(*tree.get_children())

        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, title, description, due_date, priority, category, status
            FROM Tasks
            WHERE user_id=?
            ORDER BY id
        """, (user_id,))

        for row in cursor.fetchall():
            task_id, title, desc, due, priority, category, status = row
            due_str = due.strftime("%Y-%m-%d") if due else ""

            display_status = status
            if status == "Pending" and due and due < date.today():
                display_status = "Overdue"

            tree.insert("", "end",
                        values=(task_id, title, desc, due_str,
                                priority, category, display_status))

        conn.close()

    def clear_fields():
        id_var.set("")
        title_var.set("")
        desc_var.set("")
        due_var.set("")
        priority_var.set("Medium")
        category_var.set("General")
        status_var.set("Pending")

    def add_task():
        if not title_var.get():
            messagebox.showerror("Error", "Title is required")
            return

        if date.fromisoformat(due_var.get()) < date.today():
            messagebox.showerror("Error", "Past dates are not allowed")
            return

        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO Tasks
            (user_id, title, description, due_date, priority, category, status)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            user_id,
            title_var.get(),
            desc_var.get(),
            due_var.get(),
            priority_var.get(),
            category_var.get(),
            "Pending"
        ))
        conn.commit()
        conn.close()

        clear_fields()
        load_tasks()

    # ================= UPDATED ONLY THIS FUNCTION =================
    def update_task():
        if not id_var.get():
            messagebox.showerror("Error", "Enter Task ID")
            return

        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT title, description, due_date, priority, category, status
            FROM Tasks WHERE id=? AND user_id=?
        """, (id_var.get(), user_id))

        row = cursor.fetchone()
        if not row:
            messagebox.showerror("Error", "Task not found")
            conn.close()
            return

        old_title, old_desc, old_due, old_priority, old_category, old_status = row

        new_title = title_var.get() or old_title
        new_desc = desc_var.get() or old_desc
        new_due = due_var.get() or old_due
        new_priority = priority_var.get() or old_priority
        new_category = category_var.get() or old_category
        new_status = status_var.get() or old_status

        try:
            if isinstance(new_due, str):
                new_due_date = date.fromisoformat(new_due)
            else:
                new_due_date = new_due

            if new_due_date < date.today() and new_status != "Completed":
                messagebox.showerror(
                    "Error",
                    "Past due date allowed only when marking as Completed"
                )
                conn.close()
                return
        except:
            pass

        cursor.execute("""
            UPDATE Tasks
            SET title=?, description=?, due_date=?, priority=?, category=?, status=?
            WHERE id=? AND user_id=?
        """, (
            new_title,
            new_desc,
            new_due,
            new_priority,
            new_category,
            new_status,
            id_var.get(),
            user_id
        ))

        conn.commit()
        conn.close()
        load_tasks()

    def delete_task():
        if not id_var.get():
            messagebox.showerror("Error", "Enter Task ID")
            return

        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "DELETE FROM Tasks WHERE id=? AND user_id=?",
            (id_var.get(), user_id)
        )
        conn.commit()
        conn.close()

        clear_fields()
        load_tasks()

    def fill_form(event):
        selected = tree.focus()
        values = tree.item(selected)["values"]
        if values:
            id_var.set(values[0])
            title_var.set(values[1])
            desc_var.set(values[2])
            due_var.set(values[3])
            priority_var.set(values[4])
            category_var.set(values[5])
            status_var.set("Pending" if values[6] == "Overdue" else values[6])

    # ================= FORM CARD =================
    card = tk.Frame(root, bg="#020617", padx=30, pady=20)
    card.pack(pady=10)

    def label(text, r):
        tk.Label(card, text=text, bg="#020617",
                 fg="#e5e7eb", font=("Segoe UI", 11)).grid(row=r, column=0, sticky="e", pady=6)

    label("Task ID", 0)
    ttk.Entry(card, textvariable=id_var, width=20).grid(row=0, column=1)

    label("Title", 1)
    ttk.Entry(card, textvariable=title_var, width=45, justify="center").grid(row=1, column=1, columnspan=2)

    label("Description", 2)
    ttk.Entry(card, textvariable=desc_var, width=45, justify="center").grid(row=2, column=1, columnspan=2)

    label("Due Date", 3)
    DateEntry(card, textvariable=due_var, date_pattern="yyyy-mm-dd",
              mindate=date.today(), width=18).grid(row=3, column=1, sticky="w")

    label("Priority", 4)
    ttk.Combobox(card, textvariable=priority_var,
                 values=["Low", "Medium", "High"],
                 state="readonly", width=18).grid(row=4, column=1, sticky="w")

    label("Category", 5)
    ttk.Combobox(card, textvariable=category_var,
                 values=["Work", "Study", "General"],
                 state="readonly", width=18).grid(row=5, column=1, sticky="w")

    label("Status", 6)
    ttk.Combobox(card, textvariable=status_var,
                 values=["Pending", "Completed"],
                 state="readonly", width=18).grid(row=6, column=1, sticky="w")

    btns = tk.Frame(card, bg="#020617")
    btns.grid(row=7, column=0, columnspan=3, pady=15)

    ttk.Button(btns, text="Add Task", command=add_task).grid(row=0, column=0, padx=10)
    ttk.Button(btns, text="Update Task", command=update_task).grid(row=0, column=1, padx=10)
    ttk.Button(btns, text="Delete Task", command=delete_task).grid(row=0, column=2, padx=10)

    # ================= TABLE =================
    table_frame = tk.Frame(root, bg="#0b1220")
    table_frame.pack(fill="both", expand=True, padx=20, pady=10)

    columns = ("ID", "Title", "Description", "Due Date",
               "Priority", "Category", "Status")

    tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=8)

    widths = {
        "ID": 60, "Title": 180, "Description": 240,
        "Due Date": 110, "Priority": 90,
        "Category": 110, "Status": 110
    }

    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, anchor="center", width=widths[col])

    tree.pack(side="left", fill="both", expand=True)
    tree.bind("<ButtonRelease-1>", fill_form)

    scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
    scrollbar.pack(side="right", fill="y")
    tree.configure(yscrollcommand=scrollbar.set)

    load_tasks()
    root.mainloop()
