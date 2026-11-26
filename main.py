"""Application entry point and sidebar navigation for the Restaurant System."""

import customtkinter as ctk

from billing_page import BillingPage
from dashboard_page import DashboardPage
from database import create_tables
from orders_page import OrdersPage
from products_page import ProductsPage
from theme import (
    BG_COLOR,
    SIDEBAR_COLOR,
    GREEN_COLOR,
    HOVER_COLOR,
    TEXT_COLOR,
    GRAY_COLOR,
    BORDER_COLOR,
    CARD_COLOR,
)

create_tables()

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("green")


class PlaceholderPage(ctk.CTkFrame):
    def __init__(self, parent, title):
        super().__init__(parent, fg_color="transparent")

        page_title = ctk.CTkLabel(
            self, text=title, font=("Arial", 28, "bold"), text_color=GREEN_COLOR
        )
        page_title.pack(anchor="w", pady=(10, 5))

        page_subtitle = ctk.CTkLabel(
            self,
            text="This section is coming soon",
            font=("Arial", 14),
            text_color=GRAY_COLOR,
        )
        page_subtitle.pack(anchor="w", pady=(0, 25))

        box = ctk.CTkFrame(
            self,
            fg_color=CARD_COLOR,
            corner_radius=12,
            border_width=1,
            border_color=BORDER_COLOR,
        )
        box.pack(fill="both", expand=True)


app = ctk.CTk()

app.title("RESTAURANT")
app.geometry("1200x750")
app.minsize(1000, 650)
app.configure(fg_color=BG_COLOR)

pages = {}
menu_buttons = {}


def show_page(name):
    for page in pages.values():
        page.pack_forget()
    pages[name].pack(fill="both", expand=True)

    for button_name, button in menu_buttons.items():
        if button_name == name:
            button.configure(fg_color=HOVER_COLOR)
        else:
            button.configure(fg_color="transparent")

    if name == "Dashboard":
        pages["Dashboard"].refresh()
    elif name in ("Orders", "Billing"):
        pages[name].refresh_data()
    elif name == "Products":
        pages["Products"].refresh_table()


sidebar = ctk.CTkFrame(
    app,
    width=220,
    fg_color=SIDEBAR_COLOR,
    corner_radius=0,
    border_width=1,
    border_color=BORDER_COLOR,
)
sidebar.pack(side="left", fill="y")
sidebar.pack_propagate(False)

logo_label = ctk.CTkLabel(
    sidebar, text="resturant", font=("Arial", 30, "bold"), text_color=GREEN_COLOR
)
logo_label.pack(pady=(35, 0))

logo_subtitle = ctk.CTkLabel(
    sidebar, text="RESTAURANT", font=("Arial", 13), text_color=TEXT_COLOR
)
logo_subtitle.pack(pady=(0, 35))

menu_items = ["Dashboard", "Products", "Customers", "Orders", "Billing"]

for item in menu_items:
    menu_button = ctk.CTkButton(
        sidebar,
        text=item,
        height=42,
        width=185,
        anchor="w",
        fg_color="transparent",
        hover_color=HOVER_COLOR,
        text_color=TEXT_COLOR,
        font=("Arial", 14),
        command=lambda name=item: show_page(name),
    )
    menu_button.pack(pady=5, padx=15)
    menu_buttons[item] = menu_button

main_area = ctk.CTkFrame(app, fg_color=BG_COLOR, corner_radius=0)
main_area.pack(side="left", fill="both", expand=True, padx=25, pady=20)

pages["Dashboard"] = DashboardPage(main_area)
pages["Products"] = ProductsPage(main_area)
pages["Customers"] = PlaceholderPage(main_area, "Customers")
pages["Orders"] = OrdersPage(main_area)
pages["Billing"] = BillingPage(main_area)

show_page("Dashboard")

app.mainloop()
