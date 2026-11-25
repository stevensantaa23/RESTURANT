import customtkinter as ctk

from products import show_products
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
        orders_title.pack(anchor="w", pady=(40, 15))

        orders_box = ctk.CTkFrame(
            self,
            fg_color=CARD_COLOR,
            corner_radius=12,
            border_width=1,
            border_color=BORDER_COLOR,
        )
        orders_box.pack(fill="both", expand=True)

        empty_label = ctk.CTkLabel(
            orders_box,
            text="No orders available yet",
            font=("Arial", 15),
            text_color=GRAY_COLOR,
        )
        empty_label.pack(expand=True)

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

        self.products_value.configure(text=str(len(show_products())))
