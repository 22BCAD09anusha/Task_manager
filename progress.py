import tkinter as tk
from tkinter import ttk
from db import get_connection

import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


def open_progress(user_id):
    win = tk.Toplevel()
    win.title("Progress")
    win.geometry("900x500")
    win.configure(bg="#38bdf8")   # light blue background

    # ---------------- TOP BAR ----------------
    top = tk.Frame(win, bg="#0b132b", height=60)
    top.pack(fill="x")

    tk.Label(top, text="Progress", font=("Segoe UI", 20, "bold"),
             bg="#0b132b", fg="white").pack(pady=10)

    # ---------------- MAIN AREA ----------------
    main = tk.Frame(win, bg="#38bdf8")
    main.pack(fill="both", expand=True, pady=20)

    # ---------------- LEFT CARD (STATS) ----------------
    card = tk.Frame(main, bg="#0b132b", width=380, height=320)
    card.pack(side="left", padx=40)
    card.pack_propagate(False)

    # ---------------- FETCH DATA ----------------
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT COUNT(*) FROM Tasks WHERE user_id = ?", (user_id,))
    total = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM Tasks WHERE user_id = ? AND status='Completed'", (user_id,))
    completed = cur.fetchone()[0]

    pending = total - completed
    conn.close()

    percent = int((completed / total) * 100) if total > 0 else 0

    # ---------------- STATS LABELS ----------------
    tk.Label(card, text="Task Summary", font=("Segoe UI", 16, "bold"),
             bg="#0b132b", fg="white").pack(pady=15)

    tk.Label(card, text=f"Total Tasks: {total}",
             font=("Segoe UI", 13), bg="#0b132b", fg="white").pack(pady=6)

    tk.Label(card, text=f"Completed: {completed}",
             font=("Segoe UI", 13), bg="#0b132b", fg="lightgreen").pack(pady=6)

    tk.Label(card, text=f"Pending: {pending}",
             font=("Segoe UI", 13), bg="#0b132b", fg="orange").pack(pady=6)

    tk.Label(card, text=f"{percent}% Done",
             font=("Segoe UI", 18, "bold"), bg="#0b132b", fg="cyan").pack(pady=12)

    # ---------------- PROGRESS BAR ----------------
    style = ttk.Style()
    style.theme_use("clam")
    style.configure("Progressbar.Horizontal.TProgressbar",
                    troughcolor="#1c2541",
                    background="#38bdf8",
                    thickness=22)

    bar = ttk.Progressbar(card, style="Progressbar.Horizontal.TProgressbar",
                          orient="horizontal", length=280, mode="determinate")
    bar['value'] = percent
    bar.pack(pady=10)

    # ---------------- RIGHT CARD (CHART) ----------------
    chart_card = tk.Frame(main, bg="#0b132b", width=380, height=320)
    chart_card.pack(side="left")
    chart_card.pack_propagate(False)

    tk.Label(chart_card, text="Completion Chart",
             font=("Segoe UI", 16, "bold"),
             bg="#0b132b", fg="white").pack(pady=10)

    # ---------------- PIE CHART ----------------
    fig = plt.Figure(figsize=(3.2, 3.2), dpi=100)
    ax = fig.add_subplot(111)

    if total > 0:
        labels = ['Completed', 'Pending']
        values = [completed, pending]
        colors = ['#22c55e', '#f59e0b']

        ax.pie(values, labels=labels, autopct='%1.0f%%',
               startangle=90, colors=colors)
    else:
        ax.text(0.5, 0.5, "No Tasks",
                ha='center', va='center', fontsize=14)

    ax.set_title("Tasks Status", fontsize=12)

    canvas = FigureCanvasTkAgg(fig, master=chart_card)
    canvas.draw()
    canvas.get_tk_widget().pack(pady=5)
