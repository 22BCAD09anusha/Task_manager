import tkinter as tk
from datetime import date, timedelta, datetime
from db import get_connection

import matplotlib
matplotlib.use("Agg")

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


def open_reports(user_id):
    win = tk.Toplevel()
    win.title("Reports")
    win.geometry("1100x720")
    win.configure(bg="#020617")

    # ================= MAIN =================
    main = tk.Frame(win, bg="#020617")
    main.pack(fill="both", expand=True)

    # ================= FETCH DATA =================
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT category, priority, status, due_date
        FROM Tasks WHERE user_id=?
    """, (user_id,))
    rows = cur.fetchall()
    conn.close()

    # ================= PROCESS =================
    category = {"Work": 0, "Study": 0, "General": 0}
    priority = {"Low": 0, "Medium": 0, "High": 0}

    total = completed = overdue = 0
    this_week = next_week = 0
    today = date.today()

    for c, p, s, d in rows:
        category[c] += 1
        priority[p] += 1
        total += 1

        # -------- SAFE DATE NORMALIZATION (FINAL) --------
        due_date = None
        if isinstance(d, date):
            due_date = d
        elif isinstance(d, str):
            try:
                due_date = datetime.fromisoformat(d).date()
            except Exception:
                due_date = None

        # -------- COMPLETED & OVERDUE --------
        if s == "Completed":
            completed += 1
        elif due_date and due_date < today:
            overdue += 1

        # -------- WEEKLY OUTLOOK --------
        if due_date:
            if today <= due_date <= today + timedelta(days=7):
                this_week += 1
            elif today + timedelta(days=7) < due_date <= today + timedelta(days=14):
                next_week += 1

    # ================= SCORE =================
    score = 0 if total == 0 else max(
        0,
        min(100, int((completed / total) * 80 - (overdue / total) * 40))
    )
    stars = ("⭐" * (score // 20)).ljust(5, "☆")

    # ================= TITLE =================
    tk.Label(
        main,
        text="Reports & Analytics",
        bg="#020617",
        fg="#38bdf8",
        font=("Segoe UI", 22, "bold")
    ).pack(pady=(15, 5))

    # ================= SUMMARY =================
    summary = tk.Frame(main, bg="#020617")
    summary.pack(pady=10)

    def card(title, value, color):
        f = tk.Frame(summary, bg="#0b1220", padx=30, pady=18)
        f.pack(side="left", padx=20)
        tk.Label(f, text=title, bg="#0b1220", fg="white").pack()
        tk.Label(
            f, text=value,
            bg="#0b1220", fg=color,
            font=("Segoe UI", 20, "bold")
        ).pack()

    card("Total Tasks", total, "#38bdf8")
    card("Overdue Tasks", overdue, "#ef4444")

    # ================= CHARTS =================
    charts = tk.Frame(main, bg="#020617")
    charts.pack(pady=15)

    def vbar_chart(parent, title, labels, values):
        fig = Figure(figsize=(3, 2.4), dpi=100)
        ax = fig.add_subplot(111)

        bars = ax.bar(labels, values)

        max_val = max(values) if max(values) > 0 else 1
        ax.set_ylim(0, max_val + 1)

        for bar in bars:
            h = bar.get_height()
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                h + 0.05,
                f"{int(h)}",
                ha="center",
                va="bottom",
                color="white",
                fontsize=9
            )

        fig.patch.set_facecolor("#020617")
        ax.set_facecolor("#020617")
        ax.set_title(title, color="white", fontsize=11)
        ax.tick_params(colors="white")

        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_color("white")
        ax.spines["bottom"].set_color("white")

        canvas = FigureCanvasTkAgg(fig, parent)
        canvas.draw()
        canvas.get_tk_widget().pack(side="left", padx=20)

    vbar_chart(charts, "Tasks by Category",
               list(category.keys()), list(category.values()))

    vbar_chart(charts, "Tasks by Priority",
               list(priority.keys()), list(priority.values()))

    vbar_chart(charts, "Weekly Task Outlook",
               ["This Week", "Next Week"], [this_week, next_week])

    # ================= BOTTOM PANEL =================
    bottom = tk.Frame(main, bg="#020617")
    bottom.pack(fill="x", pady=10)

    score_box = tk.Frame(bottom, bg="#0b1220", padx=30, pady=12)
    score_box.pack(fill="x", padx=60, pady=(10, 6))

    tk.Label(
        score_box,
        text="TASK PERFORMANCE SCORE",
        bg="#0b1220",
        fg="#38bdf8",
        font=("Segoe UI", 14, "bold")
    ).pack(anchor="w")

    tk.Label(
        score_box,
        text=f"{score}/100   {stars}",
        bg="#0b1220",
        fg="white",
        font=("Segoe UI", 18)
    ).pack(anchor="w")

    insight = tk.Frame(bottom, bg="#0b1220", padx=25, pady=14)
    insight.pack(fill="x", padx=60, pady=(6, 15))

    if overdue == 0:
        msg = "✅ No overdue tasks. You’re staying on track."
        color = "#22c55e"
    elif score >= 60:
        msg = "👍 Good progress. Try clearing tasks faster."
        color = "#38bdf8"
    else:
        msg = "⚠ Too many overdue tasks. Re-prioritize your workload."
        color = "#ef4444"

    tk.Label(
        insight,
        text=msg,
        bg="#0b1220",
        fg=color,
        font=("Segoe UI", 12)
    ).pack(anchor="w")
