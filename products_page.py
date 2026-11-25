import customtkinter as ctk
from tkinter import ttk, messagebox

from products import (
    add_menu_product,
    show_products,
    edit_menu_product,
    remove_menu_product,
    search_menu_products,
)
from theme import (
    CARD_COLOR,
    GREEN_COLOR,
    HOVER_COLOR,
    TEXT_COLOR,
    GRAY_COLOR,
    BORDER_COLOR,
    RED_COLOR,
    RED_HOVER_COLOR,
)

DEFAULT_CATEGORIES = ["Appetizers", "Main Dishes", "Drinks", "Desserts"]
LOW_STOCK_LIMIT = 5


class ProductsPage(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")

        self.selected_id = None
        self.products_by_id = {}

        self.build_header()

        content = ctk.CTkFrame(self, fg_color="transparent")
        content.pack(fill="both", expand=True, pady=(15, 0))

        self.build_form(content)
        self.build_table(content)

        self.refresh_table()

    def build_header(self):
        title = ctk.CTkLabel(
            self,
            text="Products",
            font=("Arial", 28, "bold"),
            text_color=GREEN_COLOR,
        )
        title.pack(anchor="w", pady=(10, 5))

        subtitle = ctk.CTkLabel(
            self,
            text="Add, edit and track the stock of your menu items",
            font=("Arial", 14),
            text_color=GRAY_COLOR,
        )
        subtitle.pack(anchor="w")

    def add_field(self, parent, label_text, padx=20):

        label = ctk.CTkLabel(
            parent, text=label_text, font=("Arial", 12), text_color=GRAY_COLOR
        )
        label.pack(anchor="w", padx=padx, pady=(8, 2))

        entry = ctk.CTkEntry(parent, height=34)
        entry.pack(fill="x", padx=padx)
        return entry

    def build_form(self, parent):
        form = ctk.CTkFrame(
            parent,
            width=290,
            fg_color=CARD_COLOR,
            corner_radius=12,
            border_width=1,
            border_color=BORDER_COLOR,
        )
        form.pack(side="left", fill="y", padx=(0, 15))
        form.pack_propagate(False)

        form_title = ctk.CTkLabel(
            form,
            text="Product details",
            font=("Arial", 18, "bold"),
            text_color=TEXT_COLOR,
        )
        form_title.pack(anchor="w", padx=20, pady=(20, 5))

        self.name_entry = self.add_field(form, "Name")

        category_label = ctk.CTkLabel(
            form, text="Category", font=("Arial", 12), text_color=GRAY_COLOR
        )
        category_label.pack(anchor="w", padx=20, pady=(8, 2))

        self.category_box = ctk.CTkComboBox(form, values=DEFAULT_CATEGORIES, height=34)
        self.category_box.pack(fill="x", padx=20)
        self.category_box.set("")

        row = ctk.CTkFrame(form, fg_color="transparent")
        row.pack(fill="x", padx=20)

        price_column = ctk.CTkFrame(row, fg_color="transparent")
        price_column.pack(side="left", fill="x", expand=True, padx=(0, 5))
        self.price_entry = self.add_field(price_column, "Price", padx=0)

        quantity_column = ctk.CTkFrame(row, fg_color="transparent")
        quantity_column.pack(side="left", fill="x", expand=True, padx=(5, 0))
        self.quantity_entry = self.add_field(quantity_column, "Quantity", padx=0)

        add_button = ctk.CTkButton(
            form,
            text="Add product",
            height=38,
            fg_color=GREEN_COLOR,
            command=self.on_add,
        )
        add_button.pack(fill="x", padx=20, pady=(22, 6))

        update_button = ctk.CTkButton(
            form,
            text="Save changes",
            height=38,
            fg_color="transparent",
            border_width=1,
            border_color=GREEN_COLOR,
            text_color=GREEN_COLOR,
            hover_color=HOVER_COLOR,
            command=self.on_update,
        )
        update_button.pack(fill="x", padx=20, pady=6)

        delete_button = ctk.CTkButton(
            form,
            text="Delete product",
            height=38,
            fg_color=RED_COLOR,
            hover_color=RED_HOVER_COLOR,
            command=self.on_delete,
        )
        delete_button.pack(fill="x", padx=20, pady=6)

        clear_button = ctk.CTkButton(
            form,
            text="Clear form",
            height=34,
            fg_color="transparent",
            text_color=GRAY_COLOR,
            hover_color=HOVER_COLOR,
            command=self.clear_form,
        )
        clear_button.pack(fill="x", padx=20, pady=(6, 10))

    def build_table(self, parent):
        table_card = ctk.CTkFrame(
            parent,
            fg_color=CARD_COLOR,
            corner_radius=12,
            border_width=1,
            border_color=BORDER_COLOR,
        )
        table_card.pack(side="left", fill="both", expand=True)

        top_bar = ctk.CTkFrame(table_card, fg_color="transparent")
        top_bar.pack(fill="x", padx=20, pady=(18, 10))

        self.search_entry = ctk.CTkEntry(
            top_bar, placeholder_text="Search by name or category", height=36
        )
        self.search_entry.pack(side="left", fill="x", expand=True)

        self.search_entry.bind("<KeyRelease>", lambda event: self.refresh_table())

        self.count_label = ctk.CTkLabel(
            top_bar, text="", font=("Arial", 13), text_color=GRAY_COLOR
        )
        self.count_label.pack(side="right", padx=(15, 0))

        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Products.Treeview",
            background=CARD_COLOR,
            fieldbackground=CARD_COLOR,
            foreground=TEXT_COLOR,
            rowheight=34,
            font=("Arial", 11),
            borderwidth=0,
        )
        style.configure(
            "Products.Treeview.Heading",
            background=GREEN_COLOR,
            foreground="white",
            font=("Arial", 11, "bold"),
            relief="flat",
            padding=6,
        )
        style.map(
            "Products.Treeview",
            background=[("selected", HOVER_COLOR)],
            foreground=[("selected", TEXT_COLOR)],
        )
        style.map("Products.Treeview.Heading", background=[("active", GREEN_COLOR)])

        table_frame = ctk.CTkFrame(table_card, fg_color="transparent")
        table_frame.pack(fill="both", expand=True, padx=20)

        columns = {
            "id": ("ID", 60, "center"),
            "name": ("Name", 220, "w"),
            "category": ("Category", 140, "w"),
            "price": ("Price", 90, "e"),
            "quantity": ("Quantity", 90, "center"),
        }

        self.table = ttk.Treeview(
            table_frame,
            columns=list(columns.keys()),
            show="headings",
            style="Products.Treeview",
            selectmode="browse",
        )

        for key, (text, width, anchor) in columns.items():
            self.table.heading(key, text=text)
            self.table.column(key, width=width, anchor=anchor, stretch=(key == "name"))

        self.table.tag_configure("low", foreground=RED_COLOR)
        self.table.bind("<<TreeviewSelect>>", self.on_select)

        scrollbar = ctk.CTkScrollbar(table_frame, command=self.table.yview)
        self.table.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side="right", fill="y")
        self.table.pack(side="left", fill="both", expand=True)

        hint = ctk.CTkLabel(
            table_card,
            text=f"Rows in red have fewer than {LOW_STOCK_LIMIT} items left",
            font=("Arial", 12),
            text_color=GRAY_COLOR,
        )
        hint.pack(anchor="w", padx=20, pady=(8, 14))

    def refresh_table(self):
        search_text = self.search_entry.get().strip()

        if search_text:
            products = search_menu_products(search_text)
        else:
            products = show_products()

        self.table.delete(*self.table.get_children())
        self.products_by_id = {}

        for product_id, name, category, price, quantity in products:
            tags = ("low",) if quantity < LOW_STOCK_LIMIT else ()

            self.table.insert(
                "",
                "end",
                iid=str(product_id),
                values=(product_id, name, category, f"{price:.2f}", quantity),
                tags=tags,
            )
            self.products_by_id[product_id] = (name, category, price, quantity)

        self.count_label.configure(text=f"{len(products)} items")

    def on_select(self, event):
        selection = self.table.selection()
        if not selection:
            return

        self.selected_id = int(selection[0])
        name, category, price, quantity = self.products_by_id[self.selected_id]
        self.fill_form(name, category, price, quantity)

    def fill_form(self, name, category, price, quantity):
        self.clear_entries()
        self.name_entry.insert(0, name)
        self.category_box.set(category)
        self.price_entry.insert(0, str(price))
        self.quantity_entry.insert(0, str(quantity))

    def clear_entries(self):
        self.name_entry.delete(0, "end")
        self.category_box.set("")
        self.price_entry.delete(0, "end")
        self.quantity_entry.delete(0, "end")

    def clear_form(self):
        self.selected_id = None
        self.table.selection_remove(self.table.selection())
        self.clear_entries()
        self.name_entry.focus()

    def read_form(self):

        name = self.name_entry.get()
        category = self.category_box.get()

        try:
            price = float(self.price_entry.get())
        except ValueError:
            raise ValueError("السعر لازم يكون رقم، مثال: 25.5")

        try:
            quantity = int(self.quantity_entry.get())
        except ValueError:
            raise ValueError("الكمية لازم تكون رقم صحيح، مثال: 10")

        return name, category, price, quantity

    def on_add(self):
        try:
            name, category, price, quantity = self.read_form()
            add_menu_product(name, category, price, quantity)
        except ValueError as error:
            messagebox.showerror("Error", str(error))
            return

        self.clear_form()
        self.refresh_table()

    def on_update(self):
        if self.selected_id is None:
            messagebox.showinfo("Select a product", "اختار منتج من الجدول الأول")
            return

        try:
            name, category, price, quantity = self.read_form()
            edit_menu_product(self.selected_id, name, category, price, quantity)
        except ValueError as error:
            messagebox.showerror("Error", str(error))
            return

        self.clear_form()
        self.refresh_table()

    def on_delete(self):
        if self.selected_id is None:
            messagebox.showinfo("Select a product", "اختار منتج من الجدول الأول")
            return

        name = self.products_by_id[self.selected_id][0]
        confirmed = messagebox.askyesno(
            "Delete product", f"متأكد إنك عايز تحذف «{name}»؟"
        )
        if not confirmed:
            return

        try:
            remove_menu_product(self.selected_id)
        except ValueError as error:
            messagebox.showerror("Error", str(error))
            return

        self.clear_form()
        self.refresh_table()
