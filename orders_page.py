from tkinter import ttk, messagebox
import customtkinter as ctk

from products import show_products
from orders import (
    add_item_to_cart,
    calculate_bill_totals,
    checkout_order,
    list_orders,
    list_order_details,
)
from theme import (
    CARD_COLOR,
    GREEN_COLOR,
    TEXT_COLOR,
    GRAY_COLOR,
    BORDER_COLOR,
    RED_COLOR,
    RED_HOVER_COLOR,
)


class OrdersPage(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")

        self.cart = []
        self.products_map = {}

        self.build_header()

        main_grid = ctk.CTkFrame(self, fg_color="transparent")
        main_grid.pack(fill="both", expand=True, pady=(12, 0))

        self.build_pos_panel(main_grid)
        self.build_history_panel(main_grid)

        self.refresh_data()

    def build_header(self):
        title = ctk.CTkLabel(
            self,
            text="Orders & Billing",
            font=("Arial", 28, "bold"),
            text_color=GREEN_COLOR,
        )
        title.pack(anchor="w", pady=(8, 4))

        subtitle = ctk.CTkLabel(
            self,
            text="Create customer orders, deduct stock automatically, and generate bills",
            font=("Arial", 14),
            text_color=GRAY_COLOR,
        )
        subtitle.pack(anchor="w")

    def build_pos_panel(self, parent):
        pos_card = ctk.CTkFrame(
            parent,
            width=430,
            fg_color=CARD_COLOR,
            corner_radius=12,
            border_width=1,
            border_color=BORDER_COLOR,
        )
        pos_card.pack(side="left", fill="both", padx=(0, 15))
        pos_card.pack_propagate(False)

        ctk.CTkLabel(
            pos_card,
            text="New Order / Bill",
            font=("Arial", 18, "bold"),
            text_color=TEXT_COLOR,
        ).pack(anchor="w", padx=18, pady=(16, 8))

        ctk.CTkLabel(
            pos_card,
            text="Customer Name (optional)",
            font=("Arial", 12),
            text_color=GRAY_COLOR,
        ).pack(anchor="w", padx=18)
        self.customer_entry = ctk.CTkEntry(
            pos_card, placeholder_text="Walk-in", height=32
        )
        self.customer_entry.pack(fill="x", padx=18, pady=(2, 10))

        ctk.CTkLabel(
            pos_card, text="Select Product", font=("Arial", 12), text_color=GRAY_COLOR
        ).pack(anchor="w", padx=18)
        self.product_combo = ctk.CTkComboBox(pos_card, values=[], height=32)
        self.product_combo.pack(fill="x", padx=18, pady=(2, 10))

        qty_row = ctk.CTkFrame(pos_card, fg_color="transparent")
        qty_row.pack(fill="x", padx=18, pady=(0, 10))

        self.qty_entry = ctk.CTkEntry(
            qty_row, placeholder_text="Qty", width=90, height=34
        )
        self.qty_entry.pack(side="left", padx=(0, 8))
        self.qty_entry.insert(0, "1")

        ctk.CTkButton(
            qty_row,
            text="Add to Order",
            height=34,
            fg_color=GREEN_COLOR,
            command=self.on_add_to_cart,
        ).pack(side="left", fill="x", expand=True)

        self.cart_table = ttk.Treeview(
            pos_card,
            columns=("item", "qty", "price", "total"),
            show="headings",
            height=7,
        )
        for col, col_title, width in [
            ("item", "Item", 150),
            ("qty", "Qty", 55),
            ("price", "Price", 75),
            ("total", "Total", 85),
        ]:
            self.cart_table.heading(col, text=col_title)
            self.cart_table.column(col, width=width, anchor="center")
        self.cart_table.pack(fill="x", padx=18, pady=(4, 8))

        ctk.CTkButton(
            pos_card,
            text="Remove Selected Item",
            height=30,
            fg_color="transparent",
            border_width=1,
            border_color=RED_COLOR,
            text_color=RED_COLOR,
            hover_color=RED_HOVER_COLOR,
            command=self.on_remove_cart_item,
        ).pack(fill="x", padx=18, pady=(0, 10))

        self.subtotal_label = ctk.CTkLabel(
            pos_card, text="Subtotal: 0.00", font=("Arial", 13), text_color=TEXT_COLOR
        )
        self.subtotal_label.pack(anchor="w", padx=18)

        self.tax_label = ctk.CTkLabel(
            pos_card, text="Tax (14%): 0.00", font=("Arial", 13), text_color=GRAY_COLOR
        )
        self.tax_label.pack(anchor="w", padx=18)

        self.total_label = ctk.CTkLabel(
            pos_card,
            text="Grand Total: 0.00",
            font=("Arial", 16, "bold"),
            text_color=GREEN_COLOR,
        )
        self.total_label.pack(anchor="w", padx=18, pady=(2, 10))

        ctk.CTkButton(
            pos_card,
            text="Confirm & Generate Bill",
            height=38,
            fg_color=GREEN_COLOR,
            command=self.on_checkout,
        ).pack(fill="x", padx=18, pady=(0, 16))

    def build_history_panel(self, parent):
        hist_card = ctk.CTkFrame(
            parent,
            fg_color=CARD_COLOR,
            corner_radius=12,
            border_width=1,
            border_color=BORDER_COLOR,
        )
        hist_card.pack(side="left", fill="both", expand=True)

        ctk.CTkLabel(
            hist_card,
            text="Invoices & Orders History",
            font=("Arial", 18, "bold"),
            text_color=TEXT_COLOR,
        ).pack(anchor="w", padx=18, pady=(16, 8))

        self.orders_table = ttk.Treeview(
            hist_card,
            columns=("id", "customer", "subtotal", "tax", "total", "date"),
            show="headings",
            height=9,
        )
        for col, col_title, width in [
            ("id", "Order #", 65),
            ("customer", "Customer", 130),
            ("subtotal", "Subtotal", 85),
            ("tax", "Tax", 75),
            ("total", "Total", 90),
            ("date", "Date/Time", 135),
        ]:
            self.orders_table.heading(col, text=col_title)
            self.orders_table.column(col, width=width, anchor="center")
        self.orders_table.pack(fill="both", expand=True, padx=18)
        self.orders_table.bind("<<TreeviewSelect>>", self.on_select_order)

        ctk.CTkLabel(
            hist_card,
            text="Selected Order Items",
            font=("Arial", 14, "bold"),
            text_color=TEXT_COLOR,
        ).pack(anchor="w", padx=18, pady=(12, 4))

        self.details_box = ctk.CTkTextbox(hist_card, height=130)
        self.details_box.pack(fill="x", padx=18, pady=(0, 16))
        self.details_box.configure(state="disabled")

    def refresh_data(self):
        products = show_products()
        self.products_map = {}
        options = []

        for prod in products:
            prod_id, name, _cat, price, qty = prod
            if qty > 0:
                label = f"{prod_id} - {name} (${price:.2f} | Stock: {qty})"
                self.products_map[label] = prod
                options.append(label)

        self.product_combo.configure(values=options)
        if options:
            self.product_combo.set(options[0])
        else:
            self.product_combo.set("")

        self.refresh_cart_view()
        self.refresh_orders_history()

    def refresh_cart_view(self):
        self.cart_table.delete(*self.cart_table.get_children())
        for idx, item in enumerate(self.cart):
            self.cart_table.insert(
                "",
                "end",
                iid=str(idx),
                values=(
                    item["name"],
                    item["quantity"],
                    f"{item['price']:.2f}",
                    f"{item['line_total']:.2f}",
                ),
            )

        subtotal, tax, total = calculate_bill_totals(self.cart)
        self.subtotal_label.configure(text=f"Subtotal: {subtotal:.2f}")
        self.tax_label.configure(text=f"Tax (14%): {tax:.2f}")
        self.total_label.configure(text=f"Grand Total: {total:.2f}")

    def on_add_to_cart(self):
        selected_label = self.product_combo.get()
        if selected_label not in self.products_map:
            messagebox.showwarning("No Product", "اختر صنفاً متاحاً في المخزون أولاً")
            return

        try:
            qty = int(self.qty_entry.get())
            add_item_to_cart(self.cart, self.products_map[selected_label], qty)
        except ValueError as err:
            messagebox.showerror("Error", str(err))
            return

        self.refresh_cart_view()

    def on_remove_cart_item(self):
        selected = self.cart_table.selection()
        if not selected:
            return
        idx = int(selected[0])
        if 0 <= idx < len(self.cart):
            self.cart.pop(idx)
            self.refresh_cart_view()

    def on_checkout(self):
        try:
            order_id, customer, subtotal, tax, total, distinct_items = checkout_order(
                self.customer_entry.get(), self.cart
            )
        except ValueError as err:
            messagebox.showerror("Cannot Checkout", str(err))
            return

        messagebox.showinfo(
            "Bill Generated",
            f"Order #{order_id} created!\n"
            f"Customer: {customer}\n"
            f"Distinct Items: {distinct_items}\n"
            f"Subtotal: {subtotal:.2f}\n"
            f"Tax: {tax:.2f}\n"
            f"Total Due: {total:.2f}",
        )

        self.cart = []
        self.customer_entry.delete(0, "end")
        self.qty_entry.delete(0, "end")
        self.qty_entry.insert(0, "1")
        self.refresh_data()

    def refresh_orders_history(self):
        self.orders_table.delete(*self.orders_table.get_children())
        for order in list_orders():
            oid, cust, sub, tax, tot, dt = order
            self.orders_table.insert(
                "",
                "end",
                iid=str(oid),
                values=(oid, cust, f"{sub:.2f}", f"{tax:.2f}", f"{tot:.2f}", dt),
            )

    def on_select_order(self, event):
        selected = self.orders_table.selection()
        if not selected:
            return
        order_id = int(selected[0])
        items = list_order_details(order_id)

        lines = [f"Invoice #{order_id} Details:", "-" * 36]
        for prod_name, unit_price, qty, line_total in items:
            lines.append(f"{prod_name} x{qty} @ {unit_price:.2f} = {line_total:.2f}")

        self.details_box.configure(state="normal")
        self.details_box.delete("1.0", "end")
        self.details_box.insert("1.0", "\n".join(lines))
        self.details_box.configure(state="disabled")
