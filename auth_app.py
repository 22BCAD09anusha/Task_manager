import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
from db import get_connection
from task_manager import open_task_manager


def open_auth():
    root = tk.Tk()
    root.title("Task Manager - Login")
    root.geometry("900x500")
    root.resizable(False, False)

    # ================= BACKGROUND =================
    bg_img = Image.open("btn_login.png").resize((900, 500))
    bg_photo = ImageTk.PhotoImage(bg_img)
    bg = tk.Label(root, image=bg_photo)
    bg.place(x=0, y=0, relwidth=1, relheight=1)
    bg.image = bg_photo

    # ================= VARIABLES =================
    username = tk.StringVar()
    password = tk.StringVar()
    show_pass = tk.BooleanVar()

    # ================= DATABASE =================
    def login():
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            "SELECT id FROM Users WHERE username=? AND password=?",
            (username.get(), password.get())
        )
        row = cur.fetchone()
        conn.close()

        if row:
            root.destroy()
            open_task_manager(row[0])
        else:
            messagebox.showerror("Login Failed", "Invalid username or password")

    def register():
        if not username.get() or not password.get():
            messagebox.showerror("Error", "All fields required")
            return
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute(
                "INSERT INTO Users (username, password) VALUES (?, ?)",
                (username.get(), password.get())
            )
            conn.commit()
            conn.close()
            messagebox.showinfo("Success", "Registration successful. You can login now.")
        except:
            messagebox.showerror("Error", "Username already exists")

    def toggle_password():
        pass_entry.config(show="" if show_pass.get() else "*")

    # ================= CHANGE PASSWORD (UPDATED) =================
    def change_password():
        if not username.get():
            messagebox.showerror("Error", "Enter your username first")
            return

        win = tk.Toplevel(root)
        win.title("Change Password")
        win.geometry("400x280")
        win.resizable(False, False)
        win.configure(bg="#020617")

        new_pass = tk.StringVar()
        confirm_pass = tk.StringVar()

        tk.Label(
            win, text="Change Password",
            font=("Segoe UI", 16, "bold"),
            fg="#38bdf8", bg="#020617"
        ).pack(pady=(15, 10))

        def input_box(label, var, show="*"):
            tk.Label(
                win, text=label,
                font=("Segoe UI", 10),
                fg="#94a3b8", bg="#020617"
            ).pack(anchor="w", padx=30)

            e = tk.Entry(
                win, textvariable=var,
                font=("Segoe UI", 11),
                bg="#020617", fg="white",
                insertbackground="white",
                bd=0, show=show
            )
            e.pack(padx=30, pady=(6, 6), fill="x")

            tk.Frame(win, bg="#38bdf8", height=1).pack(
                padx=30, pady=(0, 12), fill="x"
            )

        input_box("New Password", new_pass)
        input_box("Confirm New Password", confirm_pass)

        def update_password():
            if not new_pass.get() or not confirm_pass.get():
                messagebox.showerror("Error", "All fields required")
                return

            if new_pass.get() != confirm_pass.get():
                messagebox.showerror("Error", "Passwords do not match")
                return

            conn = get_connection()
            cur = conn.cursor()

            # Check username exists
            cur.execute(
                "SELECT id FROM Users WHERE username=?",
                (username.get(),)
            )
            row = cur.fetchone()

            if not row:
                conn.close()
                messagebox.showerror("Error", "Username not found")
                return

            # Update password
            cur.execute(
                "UPDATE Users SET password=? WHERE username=?",
                (new_pass.get(), username.get())
            )
            conn.commit()
            conn.close()

            messagebox.showinfo("Success", "Password updated successfully")
            win.destroy()

        # Buttons Frame (OK + CANCEL)
        btn_frame = tk.Frame(win, bg="#020617")
        btn_frame.pack(pady=10)

        tk.Button(
            btn_frame,
            text="OK",
            font=("Segoe UI", 10, "bold"),
            bg="#38bdf8",
            fg="#020617",
            bd=0,
            cursor="hand2",
            command=update_password,
            width=12
        ).grid(row=0, column=0, padx=10, ipady=6)

        tk.Button(
            btn_frame,
            text="CANCEL",
            font=("Segoe UI", 10, "bold"),
            bg="#020617",
            fg="#38bdf8",
            bd=1,
            highlightbackground="#38bdf8",
            highlightthickness=1,
            cursor="hand2",
            command=win.destroy,
            width=12
        ).grid(row=0, column=1, padx=10, ipady=6)

    # ================= PANEL (AUTO SIZE) =================
    panel = tk.Frame(root, bg="#020617")
    panel.place(relx=0.5, rely=0.5, anchor="center", width=460)

    # ================= TITLE =================
    tk.Label(
        panel,
        text="TASK MANAGER",
        font=("Segoe UI", 24, "bold"),
        fg="#38bdf8",
        bg="#020617"
    ).pack(pady=(30, 5))

    tk.Label(
        panel,
        text="Organize tasks • Track progress • Stay productive",
        font=("Segoe UI", 9),
        fg="#94a3b8",
        bg="#020617"
    ).pack(pady=(0, 15))

    tk.Frame(panel, bg="#38bdf8", width=200, height=2).pack(pady=(0, 30))

    # ================= INPUT FIELDS =================
    def cyber_input(label, var, show=None):
        tk.Label(
            panel,
            text=label,
            fg="#94a3b8",
            bg="#020617",
            font=("Segoe UI", 10)
        ).pack(anchor="w", padx=60)

        entry = tk.Entry(
            panel,
            textvariable=var,
            show=show,
            font=("Segoe UI", 12),
            bg="#020617",
            fg="white",
            insertbackground="white",
            bd=0
        )
        entry.pack(padx=60, pady=(8, 8), fill="x")

        tk.Frame(panel, bg="#38bdf8", height=1).pack(
            padx=60, pady=(0, 15), fill="x"
        )
        return entry

    cyber_input("Username", username)
    pass_entry = cyber_input("Password", password, "*")

    # ================= SHOW PASSWORD =================
    tk.Checkbutton(
        panel,
        text="Show Password",
        variable=show_pass,
        command=toggle_password,
        fg="#94a3b8",
        bg="#020617",
        activebackground="#020617",
        activeforeground="#38bdf8",
        selectcolor="#020617",
        font=("Segoe UI", 9)
    ).pack(anchor="w", padx=60, pady=(0, 10))

    # ================= CHANGE PASSWORD BUTTON =================
    tk.Button(
        panel,
        text="CHANGE PASSWORD",
        font=("Segoe UI", 9, "bold"),
        bg="#020617",
        fg="#38bdf8",
        bd=0,
        cursor="hand2",
        command=change_password
    ).pack(anchor="w", padx=60, pady=(0, 20))

    # ================= LOGIN BUTTON =================
    tk.Button(
        panel,
        text="LOGIN",
        font=("Segoe UI", 11, "bold"),
        bg="#38bdf8",
        fg="#020617",
        bd=0,
        cursor="hand2",
        command=login
    ).pack(pady=(0, 15), ipadx=70, ipady=12)

    # ================= REGISTER BUTTON =================
    tk.Button(
        panel,
        text="REGISTER",
        font=("Segoe UI", 10, "bold"),
        bg="#38bdf8",
        fg="#020617",
        bd=1,
        highlightbackground="#38bdf8",
        highlightthickness=1,
        cursor="hand2",
        command=register
    ).pack(pady=(0, 15), ipadx=70, ipady=10)

    root.mainloop()


# ================= START APP =================
open_auth()
