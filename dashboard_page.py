
import customtkinter as ctk

from database import get_dashboard_summary
from theme import (
    CARD_COLOR,
    GREEN_COLOR,
    TEXT_COLOR,
    GRAY_COLOR,
    BORDER_COLOR,
)


class DashboardPage(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")

        title = ctk.CTkLabel(
            self,
            text="Dashboard",
            font=("Arial", 28, "bold"),
            text_color=GREEN_COLOR,
        )
        title.pack(anchor="w", pady=(10, 5))

        subtitle = ctk.CTkLabel(
            self,
            text="Welcome to Restaurant Management System",
            font=("Arial", 14),
            text_color=GRAY_COLOR,
        )
        subtitle.pack(anchor="w", pady=(0, 25))

        stats_frame = ctk.CTkFrame(self, fg_color="transparent")
        stats_frame.pack(fill="x", pady=10)

        self.orders_value = self.create_stat_card(stats_frame, "Total Orders", "0")
        self.sales_value = self.create_stat_card(stats_frame, "Total Sales", "0.00")
        self.products_value = self.create_stat_card(stats_frame, "Products", "0")
        self.customers_value = self.create_stat_card(stats_frame, "Customers", "0")

        orders_title = ctk.CTkLabel(
            self,
            text="Recent Orders",
            font=("Arial", 21, "bold"),
            text_color=TEXT_COLOR,
        )
        orders_title.pack(anchor="w", pady=(35, 12))

        self.orders_box = ctk.CTkFrame(
            self,
            fg_color=CARD_COLOR,
            corner_radius=12,
            border_width=1,
            border_color=BORDER_COLOR,
        )
        self.orders_box.pack(fill="both", expand=True)

        self.empty_label = ctk.CTkLabel(
            self.orders_box,
            text="No orders available yet",
            font=("Arial", 15),
            text_color=GRAY_COLOR,
        )
        self.empty_label.pack(expand=True)

    def create_stat_card(self, parent, title, value):
        card = ctk.CTkFrame(
            parent,
            fg_color=CARD_COLOR,
            corner_radius=12,
            height=120,
            border_width=1,
            border_color=BORDER_COLOR,
        )
        card.pack(side="left", fill="both", expand=True, padx=7)
        card.pack_propagate(False)

        title_label = ctk.CTkLabel(
            card, text=title, font=("Arial", 13), text_color=GRAY_COLOR
        )
        title_label.pack(pady=(20, 5))

        value_label = ctk.CTkLabel(
            card, text=value, font=("Arial", 25, "bold"), text_color=GREEN_COLOR
        )
        value_label.pack()

        return value_label

    def refresh(self):
        summary = get_dashboard_summary()
        self.orders_value.configure(text=str(summary["total_orders"]))
        self.sales_value.configure(text=f"{summary['total_sales']:.2f}")
        self.products_value.configure(text=str(summary["products_count"]))
        self.customers_value.configure(text=str(summary["customers_count"]))

        for widget in self.orders_box.winfo_children():
            widget.destroy()

        recent_orders = summary["recent_orders"]
        if not recent_orders:
            empty_label = ctk.CTkLabel(
                self.orders_box,
                text="No orders available yet",
                font=("Arial", 15),
                text_color=GRAY_COLOR,
            )
            empty_label.pack(expand=True)
            return

        for order_id, customer_name, total, created_at in recent_orders:
            row = ctk.CTkFrame(self.orders_box, fg_color="transparent")
            row.pack(fill="x", padx=20, pady=8)

            ctk.CTkLabel(
                row,
                text=f"Order #{order_id}  •  {customer_name}",
                font=("Arial", 14, "bold"),
                text_color=TEXT_COLOR,
            ).pack(side="left")

            ctk.CTkLabel(
                row,
                text=f"{total:.2f}  ({created_at})",
                font=("Arial", 13),
                text_color=GREEN_COLOR,
            ).pack(side="right")
