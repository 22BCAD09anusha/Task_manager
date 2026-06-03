import tkinter as tk
from tkinter import messagebox, filedialog
from PIL import Image, ImageTk
import os, shutil
from db import get_connection


BG = "#020617"
CARD = "#0b1220"
ACCENT = "#38bdf8"
TEXT = "#e5e7eb"


class ProfilePage:
    def __init__(self, root, user_id):
        self.root = root
        self.user_id = user_id

        root.title("My Profile")
        root.geometry("520x620")
        root.resizable(False, False)
        root.configure(bg=BG)

        tk.Label(
            root, text="MY PROFILE",
            font=("Segoe UI", 22, "bold"),
            bg=BG, fg=ACCENT
        ).pack(pady=15)

        card = tk.Frame(root, bg=CARD, padx=30, pady=25)
        card.pack(padx=20, pady=10, fill="both", expand=True)

        self.photo_label = tk.Label(card, bg=CARD)
        self.photo_label.pack(pady=10)

        tk.Button(
            card, text="Upload Photo",
            bg=ACCENT, fg="black",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            command=self.upload_photo
        ).pack(pady=5)

        self.user_id_entry = self.create_row(card, "User ID", disabled=True)
        self.username_entry = self.create_row(card, "Username", disabled=True)
        self.name_entry = self.create_row(card, "Full Name")
        self.contact_entry = self.create_row(card, "Contact No")

        tk.Button(
            card, text="Update Profile",
            bg=ACCENT, fg="black",
            font=("Segoe UI", 11, "bold"),
            width=25,
            relief="flat",
            command=self.update_profile
        ).pack(pady=12)

        tk.Button(
            card, text="Change Password",
            bg="#1e293b", fg=TEXT,
            font=("Segoe UI", 11),
            width=25,
            relief="flat",
            command=self.change_password
        ).pack()

        self.load_profile()

    # =====================================================
    def create_row(self, parent, label, disabled=False):
        frame = tk.Frame(parent, bg=CARD)
        frame.pack(pady=8, fill="x")

        tk.Label(
            frame, text=label,
            bg=CARD, fg=TEXT,
            font=("Segoe UI", 10),
            width=12, anchor="w"
        ).pack(side="left")

        entry = tk.Entry(
            frame, width=30,
            bg="#020617", fg="white",
            insertbackground="white",
            relief="flat"
        )
        entry.pack(side="left", ipady=6)

        if disabled:
            entry.config(state="disabled", disabledbackground="#020617")

        return entry

    # =====================================================
    def load_profile(self):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT id, username, full_name, contact_no, profile_pic
            FROM Users WHERE id=?
        """, (self.user_id,))
        user = cur.fetchone()
        conn.close()

        self.user_id_entry.config(state="normal")
        self.user_id_entry.delete(0, tk.END)
        self.user_id_entry.insert(0, user[0])
        self.user_id_entry.config(state="disabled")

        self.username_entry.config(state="normal")
        self.username_entry.delete(0, tk.END)
        self.username_entry.insert(0, user[1])
        self.username_entry.config(state="disabled")

        self.name_entry.delete(0, tk.END)
        self.name_entry.insert(0, user[2] or "")

        self.contact_entry.delete(0, tk.END)
        self.contact_entry.insert(0, user[3] or "")

        default_img = "assets/default_profile.png"
        img_path = user[4] if user[4] and os.path.exists(user[4]) else default_img

        img = Image.open(img_path).resize((120, 120))
        self.photo = ImageTk.PhotoImage(img)
        self.photo_label.config(image=self.photo)

    # =====================================================
    def update_profile(self):
        contact = self.contact_entry.get().strip()

        # ✅ CONTACT NUMBER VALIDATION (ONLY ADDITION)
        if not contact.isdigit() or len(contact) != 10:
            messagebox.showerror(
                "Invalid Contact",
                "Contact number must be exactly 10 digits"
            )
            return

        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            UPDATE Users SET full_name=?, contact_no=?
            WHERE id=?
        """, (
            self.name_entry.get(),
            contact,
            self.user_id
        ))
        conn.commit()
        conn.close()
        messagebox.showinfo("Success", "Profile updated successfully")

    # =====================================================
    def upload_photo(self):
        path = filedialog.askopenfilename(
            filetypes=[("Images", "*.png *.jpg *.jpeg")]
        )
        if not path:
            return

        os.makedirs("profile_pics", exist_ok=True)
        new_path = f"profile_pics/user_{self.user_id}.png"
        shutil.copy(path, new_path)

        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            "UPDATE Users SET profile_pic=? WHERE id=?",
            (new_path, self.user_id)
        )
        conn.commit()
        conn.close()

        self.load_profile()
        messagebox.showinfo("Success", "Profile picture updated")

    # =====================================================
    def change_password(self):
        win = tk.Toplevel(self.root)
        win.title("Change Password")
        win.geometry("360x360")
        win.configure(bg=BG)
        win.resizable(False, False)

        tk.Label(
            win, text="CHANGE PASSWORD",
            bg=BG, fg=ACCENT,
            font=("Segoe UI", 16, "bold")
        ).pack(pady=15)

        box = tk.Frame(win, bg=CARD, padx=20, pady=20)
        box.pack(padx=20, pady=10, fill="both", expand=True)

        def field(text):
            tk.Label(box, text=text, bg=CARD, fg=TEXT).pack(anchor="w")
            e = tk.Entry(
                box, show="*",
                bg="#020617", fg="white",
                insertbackground="white",
                relief="flat"
            )
            e.pack(fill="x", ipady=6, pady=5)
            return e

        old = field("Old Password")
        new = field("New Password")
        confirm = field("Confirm Password")

        def update():
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("SELECT password FROM Users WHERE id=?", (self.user_id,))
            db_pwd = cur.fetchone()[0]

            if old.get() != db_pwd:
                messagebox.showerror("Error", "Old password incorrect")
                conn.close()
                return

            if new.get() != confirm.get():
                messagebox.showerror("Error", "Passwords do not match")
                conn.close()
                return

            cur.execute(
                "UPDATE Users SET password=? WHERE id=?",
                (new.get(), self.user_id)
            )
            conn.commit()
            conn.close()

            messagebox.showinfo("Success", "Password changed successfully")
            win.destroy()

        tk.Button(
            box, text="Update Password",
            bg=ACCENT, fg="black",
            font=("Segoe UI", 11, "bold"),
            relief="flat",
            command=update
        ).pack(pady=10)
