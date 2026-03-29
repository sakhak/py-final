"""
ui/report_ui.py - Module 5: Reports & Analytics UI
Uses Pandas (via ReportService) + Matplotlib for charts
"""
import tkinter as tk
from tkinter import ttk, messagebox
from ui.styles import *
from services.report_service import ReportService

import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure


# ── Colour palette shared with the app ────────────────────────────────────────
_COLORS = ["#FF6B35","#1B2B4B","#28A745","#17A2B8","#FFC107","#DC3545","#6C757D"]


class ReportUI(ttk.Frame):
    """UI panel for Reports & Analytics (Module 5)."""

    def __init__(self, parent):
        super().__init__(parent)
        self.configure(style="TFrame")
        self._svc = ReportService()
        self._build_ui()
        self._show_dashboard()

    # ── Layout ────────────────────────────────────────────────────────────────

    def _build_ui(self):
        bar = tk.Frame(self, bg=NAV_BG, pady=10)
        bar.pack(fill="x")
        tk.Label(bar, text="📊  Reports & Analytics",
                 bg=NAV_BG, fg="white", font=FONT_H1).pack(side="left", padx=16)

        # Report selector buttons
        nav = tk.Frame(self, bg=BG, pady=6)
        nav.pack(fill="x", padx=10)

        reports = [
            ("🏠 Dashboard",          self._show_dashboard),
            ("📅 Monthly Revenue",     self._show_monthly_revenue),
            ("🏢 Unit Status",         self._show_unit_status),
            ("👤 Agent Performance",   self._show_agent_performance),
            ("💳 Property Type Rev.",  self._show_type_revenue),
            ("📋 Payment Statistics",  self._show_payment_stats),
        ]
        for label, cmd in reports:
            ttk.Button(nav, text=label, style="Nav.TButton",
                       command=cmd).pack(side="left", padx=3)

        # Content area (canvas replaces itself on each report)
        self._content = ttk.Frame(self, style="TFrame")
        self._content.pack(fill="both", expand=True, padx=10, pady=6)

    def _clear(self):
        for w in self._content.winfo_children():
            w.destroy()

    # ── 1. Dashboard KPI Cards ─────────────────────────────────────────────────

    def _show_dashboard(self):
        self._clear()
        data = self._svc.get_dashboard_summary()

        title = ttk.Label(self._content, text="Dashboard Overview",
                          style="Title.TLabel")
        title.pack(anchor="w", pady=(6, 12))

        # KPI cards grid
        grid = tk.Frame(self._content, bg=BG)
        grid.pack(fill="x")

        kpis = [
            ("🏢 Properties",       data["properties"],     NAV_BG),
            ("🔑 Total Units",       data["total_units"],    "#2C3E50"),
            ("✅ Available",          data["available"],      SUCCESS),
            ("🏠 Sold",              data["sold"],           "#E85D04"),
            ("🔒 Rented",            data["rented"],         INFO),
            ("👤 Active Agents",     data["active_agents"],  "#6F42C1"),
            ("📄 Active Contracts",  data["active_contracts"],WARNING[:7]),
            ("💰 Revenue Collected", f"${data['total_revenue']:,.0f}", DANGER),
        ]
        for col, (title_txt, val, color) in enumerate(kpis):
            card = tk.Frame(grid, bg=color, padx=14, pady=14,
                            relief="flat", bd=0)
            card.grid(row=0, column=col, padx=6, pady=6, sticky="nsew")
            tk.Label(card, text=str(val), bg=color, fg="white",
                     font=("Segoe UI", 20, "bold")).pack()
            tk.Label(card, text=title_txt, bg=color, fg="#DDDDDD",
                     font=FONT_SM).pack()
            grid.columnconfigure(col, weight=1)

        # Mini chart: unit status donut
        rows = self._svc.get_unit_status_distribution()
        if not rows.empty:
            self._embed_chart(self._content, lambda fig: self._donut(
                fig, rows["status"].tolist(), rows["count"].tolist(),
                "Unit Status Distribution"))

    # ── 2. Monthly Revenue Bar Chart ──────────────────────────────────────────

    def _show_monthly_revenue(self):
        self._clear()
        ttk.Label(self._content, text="Monthly Revenue (Last 12 Months)",
                  style="Title.TLabel").pack(anchor="w", pady=(6, 8))
        df = self._svc.get_monthly_revenue()

        if df.empty:
            ttk.Label(self._content,
                      text="No payment data yet. Add payments to see the chart.",
                      font=FONT_REG).pack(pady=40)
            return

        def draw(fig):
            ax = fig.add_subplot(111)
            bars = ax.bar(df["month"], df["revenue"], color=_COLORS[0], width=0.6,
                          edgecolor="white")
            ax.set_xlabel("Month", fontsize=10)
            ax.set_ylabel("Revenue ($)", fontsize=10)
            ax.set_title("Monthly Revenue Trend", fontsize=12, fontweight="bold")
            ax.tick_params(axis="x", rotation=45)
            # Value labels on bars
            for bar in bars:
                h = bar.get_height()
                ax.text(bar.get_x() + bar.get_width() / 2, h,
                        f"${h:,.0f}", ha="center", va="bottom", fontsize=8)
            ax.grid(axis="y", alpha=0.3)
            fig.tight_layout()

        self._embed_chart(self._content, draw, height=5)

        # Pandas summary table
        self._show_df_table(self._content, df,
                            {"month": "Month", "revenue": "Revenue ($)"})

    # ── 3. Unit Status Distribution ────────────────────────────────────────────

    def _show_unit_status(self):
        self._clear()
        ttk.Label(self._content, text="Unit Status Distribution",
                  style="Title.TLabel").pack(anchor="w", pady=(6, 8))
        df = self._svc.get_unit_status_distribution()

        if df.empty:
            ttk.Label(self._content,
                      text="No units found. Add properties and units first.",
                      font=FONT_REG).pack(pady=40)
            return

        pane = ttk.Frame(self._content)
        pane.pack(fill="both", expand=True)

        # Pie + Bar side by side
        def draw(fig):
            ax1 = fig.add_subplot(121)
            ax2 = fig.add_subplot(122)
            colors = _COLORS[:len(df)]

            # Pie
            ax1.pie(df["count"], labels=df["status"], autopct="%1.1f%%",
                    colors=colors, startangle=140, textprops={"fontsize": 10})
            ax1.set_title("Proportion", fontweight="bold")

            # Bar
            bars = ax2.bar(df["status"], df["count"], color=colors)
            ax2.set_ylabel("Count")
            ax2.set_title("Count by Status", fontweight="bold")
            for bar in bars:
                h = bar.get_height()
                ax2.text(bar.get_x() + bar.get_width() / 2, h,
                         str(int(h)), ha="center", va="bottom", fontsize=10)
            ax2.grid(axis="y", alpha=0.3)
            fig.tight_layout()

        self._embed_chart(self._content, draw, height=5)
        self._show_df_table(self._content, df,
                            {"status": "Status", "count": "Units"})

    # ── 4. Agent Performance ───────────────────────────────────────────────────

    def _show_agent_performance(self):
        self._clear()
        ttk.Label(self._content, text="Agent Performance Analysis",
                  style="Title.TLabel").pack(anchor="w", pady=(6, 8))
        df = self._svc.get_agent_performance()

        if df.empty:
            ttk.Label(self._content, text="No agent data yet.",
                      font=FONT_REG).pack(pady=40)
            return

        def draw(fig):
            ax1 = fig.add_subplot(121)
            ax2 = fig.add_subplot(122)

            # Revenue bar
            colors = _COLORS[:len(df)]
            bars = ax1.barh(df["name"], df["total_revenue"], color=colors)
            ax1.set_xlabel("Total Revenue ($)")
            ax1.set_title("Revenue by Agent", fontweight="bold")
            ax1.grid(axis="x", alpha=0.3)
            for bar in bars:
                w = bar.get_width()
                ax1.text(w, bar.get_y() + bar.get_height() / 2,
                         f" ${w:,.0f}", va="center", fontsize=8)

            # Commission earned bar
            ax2.barh(df["name"], df["commission_earned"], color=_COLORS[4])
            ax2.set_xlabel("Commission Earned ($)")
            ax2.set_title("Commission Earned", fontweight="bold")
            ax2.grid(axis="x", alpha=0.3)

            fig.tight_layout()

        self._embed_chart(self._content, draw, height=4)
        cols = {"name": "Agent", "total_contracts": "Contracts",
                "total_revenue": "Revenue ($)", "commission_rate": "Rate %",
                "commission_earned": "Earned ($)"}
        self._show_df_table(self._content, df, cols)

    # ── 5. Revenue by Property Type ────────────────────────────────────────────

    def _show_type_revenue(self):
        self._clear()
        ttk.Label(self._content, text="Revenue by Property Type",
                  style="Title.TLabel").pack(anchor="w", pady=(6, 8))
        df = self._svc.get_revenue_by_type()

        if df.empty:
            ttk.Label(self._content,
                      text="No payment data yet.",
                      font=FONT_REG).pack(pady=40)
            return

        def draw(fig):
            ax = fig.add_subplot(111)
            colors = _COLORS[:len(df)]
            wedges, texts, autotexts = ax.pie(
                df["revenue"], labels=df["property_type"],
                autopct="%1.1f%%", colors=colors,
                startangle=90, textprops={"fontsize": 10})
            ax.set_title("Revenue Distribution by Property Type",
                         fontsize=12, fontweight="bold")
            fig.tight_layout()

        self._embed_chart(self._content, draw, height=5)
        self._show_df_table(self._content, df,
                            {"property_type": "Type", "revenue": "Revenue ($)"})

    # ── 6. Payment Statistics ──────────────────────────────────────────────────

    def _show_payment_stats(self):
        self._clear()
        ttk.Label(self._content, text="Payment Statistics (Pandas describe)",
                  style="Title.TLabel").pack(anchor="w", pady=(6, 8))
        stats = self._svc.get_payment_statistics()

        if not stats:
            ttk.Label(self._content,
                      text="No payment records yet.",
                      font=FONT_REG).pack(pady=40)
            return

        # Stats card
        s   = stats.get("statistics", {})
        card = tk.Frame(self._content, bg=CARD_BG, padx=20, pady=14,
                        relief="ridge", bd=1)
        card.pack(fill="x", padx=10, pady=6)
        tk.Label(card, text="Amount Descriptive Statistics",
                 bg=CARD_BG, fg=TXT, font=FONT_H3).grid(
            row=0, column=0, columnspan=4, sticky="w", pady=(0, 8))

        stat_items = [
            ("Count",  f"{s.get('count', 0):.0f}"),
            ("Mean",   f"${s.get('mean', 0):,.2f}"),
            ("Min",    f"${s.get('min', 0):,.2f}"),
            ("Max",    f"${s.get('max', 0):,.2f}"),
            ("Std Dev",f"${s.get('std', 0):,.2f}"),
            ("25%",    f"${s.get('25%', 0):,.2f}"),
            ("50% (Median)", f"${s.get('50%', 0):,.2f}"),
            ("75%",    f"${s.get('75%', 0):,.2f}"),
        ]
        for i, (label, val) in enumerate(stat_items):
            col = (i % 4) * 2
            row = 1 + i // 4
            tk.Label(card, text=label + ":", bg=CARD_BG,
                     fg=TXT_MUTE, font=FONT_SM).grid(
                row=row, column=col, sticky="e", padx=(8, 2))
            tk.Label(card, text=val, bg=CARD_BG,
                     fg=TXT, font=FONT_H3).grid(
                row=row, column=col + 1, sticky="w", padx=(0, 16))

        # Side-by-side: by method + by status
        pane = ttk.Frame(self._content)
        pane.pack(fill="both", expand=True, pady=4)

        def draw(fig):
            ax1 = fig.add_subplot(121)
            ax2 = fig.add_subplot(122)

            by_method = stats.get("by_method", {})
            if by_method:
                ax1.bar(list(by_method.keys()), list(by_method.values()),
                        color=_COLORS, edgecolor="white")
                ax1.set_title("Revenue by Payment Method", fontweight="bold")
                ax1.set_ylabel("Amount ($)")
                ax1.tick_params(axis="x", rotation=20)
                ax1.grid(axis="y", alpha=0.3)

            by_status = stats.get("by_status", {})
            if by_status:
                status_colors = {
                    "Paid": SUCCESS, "Pending": WARNING, "Overdue": DANGER
                }
                sc = [status_colors.get(k, INFO) for k in by_status]
                ax2.bar(list(by_status.keys()), list(by_status.values()),
                        color=sc, edgecolor="white")
                ax2.set_title("Amount by Payment Status", fontweight="bold")
                ax2.set_ylabel("Amount ($)")
                ax2.grid(axis="y", alpha=0.3)

            fig.tight_layout()

        self._embed_chart(self._content, draw, height=4)

    # ── Chart helpers ──────────────────────────────────────────────────────────

    def _embed_chart(self, parent, draw_fn, height: int = 4):
        """Create a Matplotlib figure, call draw_fn(fig), embed in Tkinter."""
        fig = Figure(figsize=(10, height), dpi=96, facecolor=BG)
        draw_fn(fig)
        canvas = FigureCanvasTkAgg(fig, master=parent)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, pady=4)

    def _donut(self, fig, labels: list, values: list, title: str):
        ax = fig.add_subplot(111)
        colors = _COLORS[:len(labels)]
        wedges, texts, autotexts = ax.pie(
            values, labels=labels, autopct="%1.0f%%",
            colors=colors, startangle=90,
            wedgeprops={"width": 0.55},
            textprops={"fontsize": 10})
        ax.set_title(title, fontsize=11, fontweight="bold")
        fig.tight_layout()

    def _show_df_table(self, parent, df, col_map: dict):
        """Render a Pandas DataFrame as a styled Treeview table."""
        sub_cols = [(k, v, max(80, len(v) * 9)) for k, v in col_map.items()]
        tree = make_treeview(parent, sub_cols, height=min(8, len(df) + 1))
        for i, (_, row) in enumerate(df.iterrows()):
            tag = "even" if i % 2 == 0 else "odd"
            vals = []
            for k in col_map:
                val = row[k]
                if isinstance(val, float):
                    vals.append(f"{val:,.2f}")
                else:
                    vals.append(str(val))
            tree.insert("", "end", values=vals, tags=(tag,))