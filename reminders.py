import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
from datetime import datetime, timedelta
import threading
import time
import random

from twilio.rest import Client

from db import get_connection
from whatsapp_config import TWILIO_SID, TWILIO_TOKEN, TWILIO_WHATSAPP


# ================= WHATSAPP =================
def get_user_phone(user_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT contact_no FROM Users WHERE id=?", (user_id,))
    row = cur.fetchone()
    conn.close()
    return row[0] if row else None


def send_whatsapp(phone, msg):
    try:
        phone = phone.strip()

        if len(phone) != 10 or not phone.isdigit():
            print("❌ Invalid phone in DB:", phone)
            return False

        to_no = f"whatsapp:+91{phone}"
        print("📤 Sending WhatsApp to:", to_no)

        client = Client(TWILIO_SID, TWILIO_TOKEN)
        message = client.messages.create(
            from_=TWILIO_WHATSAPP,   # whatsapp:+14155238886
            to=to_no,
            body=msg
        )

        print("✅ WhatsApp sent SID:", message.sid)
        return True

    except Exception as e:
        print("❌ WhatsApp error:", e)
        return False


# ================= POPUP =================
def show_reminder_popup(root, message, rid, snooze_callback):
    popup = tk.Toplevel(root)
    popup.title("🔔 Reminder")
    popup.geometry("360x190")
    popup.configure(bg="#020617")
    popup.attributes("-topmost", True)

    tk.Label(popup, text="🔔 Reminder",
             bg="#020617", fg="#38bdf8",
             font=("Segoe UI", 16, "bold")).pack(pady=8)

    tk.Label(popup, text=message,
             bg="#020617", fg="white",
             wraplength=320,
             font=("Segoe UI", 11)).pack(pady=5)

    def mark_done():
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("UPDATE Reminders SET sent=1 WHERE id=?", (rid,))
        conn.commit()
        conn.close()
        popup.destroy()

    btns = tk.Frame(popup, bg="#020617")
    btns.pack(pady=10)

    ttk.Button(btns, text="✓ Done", command=mark_done)\
        .grid(row=0, column=0, padx=6)

    ttk.Button(btns, text="😴 Snooze 5m",
               command=lambda: [snooze_callback(5), popup.destroy()])\
        .grid(row=0, column=1)

    ttk.Button(btns, text="😴 Snooze 10m",
               command=lambda: [snooze_callback(10), popup.destroy()])\
        .grid(row=0, column=2)

    ttk.Button(btns, text="😴 Snooze 30m",
               command=lambda: [snooze_callback(30), popup.destroy()])\
        .grid(row=1, column=1, pady=5)


# ================= WATCHER =================
def reminder_watcher(user_id, root):
    while True:
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("""
                SELECT id, reminder_time, message
                FROM Reminders
                WHERE user_id=? AND sent=0
            """, (user_id,))
            rows = cur.fetchall()
            conn.close()

            now = datetime.now()

            for rid, rtime, msg in rows:
                if isinstance(rtime, str):
                    rtime = datetime.fromisoformat(rtime)

                if rtime <= now:
                    print("🚀 Triggering reminder:", msg)

                    def snooze(mins, rid=rid):
                        new_time = datetime.now() + timedelta(minutes=mins)
                        c = get_connection()
                        cu = c.cursor()
                        cu.execute("""
                            UPDATE Reminders
                            SET reminder_time=?, sent=0
                            WHERE id=?
                        """, (new_time, rid))
                        c.commit()
                        c.close()

                    root.after(0, lambda m=msg, r=rid, s=snooze:
                               show_reminder_popup(root, m, r, s))

                    phone = get_user_phone(user_id)
                    print("📱 Phone from DB:", phone)

                    if phone:
                        quotes = [
                            "💪 You’ve got this!",
                            "🔥 Stay focused and finish strong!",
                            "🌟 Small steps lead to big success!",
                            "🚀 One task closer to your goals!",
                        ]
                        motivation = random.choice(quotes)

                        reminder_text = (
                            "⏰ *Reminder Alert!* 🔔\n\n"
                            f"📝 *Task:* {msg}\n\n"
                            f"📅 *Time:* {rtime.strftime('%d %b %Y, %I:%M %p')}\n\n"
                            f"{motivation}\n"
                            "— Your Task Manager ✅"
                        )

                        send_whatsapp(phone, reminder_text)

        except Exception as e:
            print("❌ Watcher error:", e)

        time.sleep(30)


# ================= UI =================
def open_reminders(user_id):
    root = tk.Toplevel()
    root.title("🔔 Reminders")
    root.geometry("760x520")
    root.configure(bg="#0f172a")

    threading.Thread(
        target=reminder_watcher,
        args=(user_id, root),
        daemon=True
    ).start()

    msg_var = tk.StringVar()
    time_var = tk.StringVar()
    task_id_var = tk.StringVar()

    tk.Label(root, text="🔔 Task Reminders",
             bg="#0f172a", fg="white",
             font=("Segoe UI", 20, "bold")).pack(pady=10)

    card = tk.Frame(root, bg="#020617", padx=20, pady=15)
    card.pack(pady=10)

    tk.Label(card, text="Task ID", bg="#020617", fg="white")\
        .grid(row=0, column=0, sticky="w")
    ttk.Entry(card, textvariable=task_id_var, width=15)\
        .grid(row=0, column=1, sticky="w")

    tk.Label(card, text="Message", bg="#020617", fg="white")\
        .grid(row=1, column=0, sticky="w")
    ttk.Entry(card, textvariable=msg_var, width=35)\
        .grid(row=1, column=1)

    tk.Label(card, text="Date", bg="#020617", fg="white")\
        .grid(row=2, column=0, sticky="w")
    date_entry = DateEntry(card, date_pattern="yyyy-mm-dd", width=18)
    date_entry.grid(row=2, column=1, sticky="w")

    tk.Label(card, text="Time (HH:MM)", bg="#020617", fg="white")\
        .grid(row=3, column=0, sticky="w")
    ttk.Entry(card, textvariable=time_var, width=10)\
        .grid(row=3, column=1, sticky="w")

    def add_reminder():
        try:
            dt = datetime.strptime(
                date_entry.get() + " " + time_var.get(),
                "%Y-%m-%d %H:%M"
            )
        except:
            messagebox.showerror("Error", "Time format should be HH:MM")
            return

        task_id = task_id_var.get().strip()
        task_id = int(task_id) if task_id else None

        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO Reminders (user_id, task_id, reminder_time, message, sent)
            VALUES (?, ?, ?, ?, 0)
        """, (user_id, task_id, dt, msg_var.get()))
        conn.commit()
        conn.close()

        task_id_var.set("")
        msg_var.set("")
        time_var.set("")
        load_reminders()

    def delete_reminder():
        sel = tree.focus()
        if not sel:
            return
        rid = tree.item(sel)["values"][0]
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("DELETE FROM Reminders WHERE id=?", (rid,))
        conn.commit()
        conn.close()
        load_reminders()

    ttk.Button(card, text="➕ Add Reminder", command=add_reminder)\
        .grid(row=4, column=0, pady=10)
    ttk.Button(card, text="🗑 Delete", command=delete_reminder)\
        .grid(row=4, column=1, pady=10)

    frame = tk.Frame(root)
    frame.pack(fill="both", expand=True, padx=10, pady=10)

    tree = ttk.Treeview(
        frame,
        columns=("ID", "TaskID", "Time", "Message", "Sent"),
        show="headings"
    )
    for c in ("ID", "TaskID", "Time", "Message", "Sent"):
        tree.heading(c, text=c)
    tree.pack(fill="both", expand=True)

    def load_reminders():
        tree.delete(*tree.get_children())
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT id, task_id, reminder_time, message, sent
            FROM Reminders WHERE user_id=?
            ORDER BY reminder_time
        """, (user_id,))
        for r in cur.fetchall():
            tree.insert("", "end",
                        values=(r[0], r[1], r[2], r[3], "Yes" if r[4] else "No"))
        conn.close()

    load_reminders()
