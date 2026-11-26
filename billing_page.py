

import os
from tkinter import ttk, messagebox
import customtkinter as ctk

from orders import list_orders, list_order_details
from theme import (
    CARD_COLOR,
    GREEN_COLOR,
    HOVER_COLOR,
    TEXT_COLOR,
    GRAY_COLOR,
    BORDER_COLOR,
)


class BillingPage(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")

        self.selected_order = None
        self.orders_by_id = {}

        self.build_header()

        content = ctk.CTkFrame(self, fg_color="transparent")
        content.pack(fill="both", expand=True, pady=(12, 0))

        self.build_invoices_table(content)
        self.build_receipt_preview(content)

        self.refresh_data()

    def build_header(self):
        top_row = ctk.CTkFrame(self, fg_color="transparent")
        top_row.pack(fill="x", pady=(8, 4))

        title = ctk.CTkLabel(
            top_row,
            text="Billing & Invoices",
            font=("Arial", 28, "bold"),
            text_color=GREEN_COLOR,
        )
        title.pack(side="left")

        refresh_btn = ctk.CTkButton(
            top_row,
            text="Refresh",
            width=100,
            height=34,
            fg_color="transparent",
            border_width=1,
            border_color=GREEN_COLOR,
            text_color=GREEN_COLOR,
            hover_color=HOVER_COLOR,
            command=self.refresh_data,
        )
        refresh_btn.pack(side="right")

        subtitle = ctk.CTkLabel(
            self,
            text="Review generated bills, inspect tax breakdowns, and export receipts",
            font=("Arial", 14),
            text_color=GRAY_COLOR,
        )
        subtitle.pack(anchor="w")

    def build_invoices_table(self, parent):
        left_card = ctk.CTkFrame(
            parent,
            fg_color=CARD_COLOR,
            corner_radius=12,
            border_width=1,
            border_color=BORDER_COLOR,
        )
        left_card.pack(side="left", fill="both", expand=True, padx=(0, 15))

        header_bar = ctk.CTkFrame(left_card, fg_color="transparent")
        header_bar.pack(fill="x", padx=18, pady=(16, 10))

        ctk.CTkLabel(
            header_bar,
            text="All Bills",
            font=("Arial", 18, "bold"),
            text_color=TEXT_COLOR,
        ).pack(side="left")

        self.revenue_label = ctk.CTkLabel(
            header_bar,
            text="Total Billed: 0.00",
            font=("Arial", 14, "bold"),
            text_color=GREEN_COLOR,
        )
        self.revenue_label.pack(side="right")

        self.bills_table = ttk.Treeview(
            left_card,
            columns=("id", "customer", "subtotal", "tax", "total", "date"),
            show="headings",
        )
        for col, col_title, width in [
            ("id", "Bill #", 65),
            ("customer", "Customer", 130),
            ("subtotal", "Subtotal", 85),
            ("tax", "Tax (14%)", 85),
            ("total", "Total", 90),
            ("date", "Date/Time", 135),
        ]:
            self.bills_table.heading(col, text=col_title)
            self.bills_table.column(col, width=width, anchor="center")

        self.bills_table.pack(fill="both", expand=True, padx=18, pady=(0, 18))
        self.bills_table.bind("<<TreeviewSelect>>", self.on_select_bill)

    def build_receipt_preview(self, parent):
        right_card = ctk.CTkFrame(
            parent,
            width=370,
            fg_color=CARD_COLOR,
            corner_radius=12,
            border_width=1,
            border_color=BORDER_COLOR,
        )
        right_card.pack(side="left", fill="both")
        right_card.pack_propagate(False)

        ctk.CTkLabel(
            right_card,
            text="Receipt Preview",
            font=("Arial", 18, "bold"),
            text_color=TEXT_COLOR,
        ).pack(anchor="w", padx=18, pady=(16, 8))

        self.receipt_box = ctk.CTkTextbox(
            right_card,
            font=("Courier New", 12),
        )
        self.receipt_box.pack(fill="both", expand=True, padx=18, pady=(0, 12))
        self.set_receipt_text("Select a bill from the table to preview its receipt.")

        export_btn = ctk.CTkButton(
            right_card,
            text="Export Receipt (.txt)",
            height=38,
            fg_color=GREEN_COLOR,
            command=self.on_export_receipt,
        )
        export_btn.pack(fill="x", padx=18, pady=(0, 16))

    def set_receipt_text(self, text):
        self.receipt_box.configure(state="normal")
        self.receipt_box.delete("1.0", "end")
        self.receipt_box.insert("1.0", text)
        self.receipt_box.configure(state="disabled")

    def refresh_data(self):
        self.bills_table.delete(*self.bills_table.get_children())
        self.orders_by_id = {}
        self.selected_order = None

        orders = list_orders()
        total_revenue = 0.0

        for order in orders:
            oid, customer, subtotal, tax, total, created_at = order
            total_revenue += float(total)
            self.orders_by_id[oid] = order
            self.bills_table.insert(
                "",
                "end",
                iid=str(oid),
                values=(
                    oid,
                    customer,
                    f"{subtotal:.2f}",
                    f"{tax:.2f}",
                    f"{total:.2f}",
                    created_at,
                ),
            )

        self.revenue_label.configure(text=f"Total Billed: {total_revenue:.2f}")
        self.set_receipt_text("Select a bill from the table to preview its receipt.")

    def format_receipt(self, order, items):
        oid, customer, subtotal, tax, total, created_at = order
        lines = [
            "========================================",
            "           RESTAURANT RECEIPT           ",
            "========================================",
            f"Bill No   : #{oid}",
            f"Customer  : {customer}",
            f"Date/Time : {created_at}",
            "----------------------------------------",
            f"{'Item':<18}{'Qty':>4}{'Price':>8}{'Total':>10}",
            "----------------------------------------",
        ]
        for name, unit_price, qty, line_total in items:
            short_name = name[:17]
            lines.append(
                f"{short_name:<18}{qty:>4}{unit_price:>8.2f}{line_total:>10.2f}"
            )

        lines.extend(
            [
                "----------------------------------------",
                f"{'Subtotal:':<28}{subtotal:>12.2f}",
                f"{'Tax (14%):':<28}{tax:>12.2f}",
                f"{'GRAND TOTAL:':<28}{total:>12.2f}",
                "========================================",
                "        Thank you for dining with us!   ",
            ]
        )
        return "\n".join(lines)

    def on_select_bill(self, _event):
        selected = self.bills_table.selection()
        if not selected:
            return

        oid = int(selected[0])
        self.selected_order = self.orders_by_id.get(oid)
        if not self.selected_order:
            return

        items = list_order_details(oid)
        receipt_text = self.format_receipt(self.selected_order, items)
        self.set_receipt_text(receipt_text)

    def on_export_receipt(self):
        if not self.selected_order:
            messagebox.showinfo("Select a Bill", "اختار فاتورة من الجدول الأول")
            return

        oid = self.selected_order[0]
        items = list_order_details(oid)
        receipt_text = self.format_receipt(self.selected_order, items)

        filename = f"receipt_{oid}.txt"
        with open(filename, "w", encoding="utf-8") as file:
            file.write(receipt_text)

        full_path = os.path.abspath(filename)
        messagebox.showinfo("Receipt Exported", f"تم حفظ الفاتورة في:\n{full_path}")