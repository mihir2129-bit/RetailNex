
import streamlit as st
import pandas as pd
import sqlite3
from auth import login, logout, employees

from pathlib import Path
from datetime import datetime
from uuid import uuid4
from io import BytesIO
from html import escape
from PIL import Image
from contextlib import contextmanager
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="RetailNex",
    page_icon="🛍️",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# ==========================================
# DATABASE CONNECTION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent
role, username = login(BASE_DIR)
DATA_DIR = Path(st.session_state.demo_dir.name) if role == "Guest" else BASE_DIR
DB_PATH = DATA_DIR / "grocery.db"
IMAGE_DIR = DATA_DIR / "images"

IMAGE_DIR.mkdir(exist_ok=True)


@contextmanager
def connect_db():

    conn = sqlite3.connect(DB_PATH)

    try:
        with conn:
            yield conn
    finally:
        conn.close()


def current_time():

    return datetime.now().strftime(
        "%d-%m-%Y %I:%M:%S %p"
    )


def money(value):

    return f"₹{value:,.2f}"


# ==========================================
# DEFAULT PRODUCTS
# ==========================================
# Name, Brand, Category, Purchase Price,
# Selling Price, Stock, Icon

default_products = [

    # FRUITS

    ("Apple", "Fresh", "Fruits", 80, 120, 50, "🍎"),
    ("Banana", "Fresh", "Fruits", 30, 50, 50, "🍌"),
    ("Orange", "Fresh", "Fruits", 50, 80, 50, "🍊"),
    ("Strawberry", "Fresh", "Fruits", 100, 150, 50, "🍓"),

    # VEGETABLES

    ("Tomato", "Fresh", "Vegetables", 25, 40, 50, "🍅"),
    ("Potato", "Fresh", "Vegetables", 20, 35, 50, "🥔"),
    ("Carrot", "Fresh", "Vegetables", 30, 50, 50, "🥕"),

    # DAIRY

    ("Milk", "Local", "Dairy", 25, 30, 50, "🥛"),
    ("Cheese", "Local", "Dairy", 110, 150, 50, "🧀"),
    ("Butter", "Local", "Dairy", 45, 60, 50, "🧈"),
    ("Amul Gold Milk", "Amul", "Dairy", 28, 35, 50, "🥛"),
    ("Amul Butter", "Amul", "Dairy", 48, 60, 50, "🧈"),

    # BAKERY

    ("Bread", "Local", "Bakery", 30, 45, 50, "🍞"),
    ("Croissant", "Local", "Bakery", 45, 70, 50, "🥐"),

    # GROCERY

    ("Rice", "Local", "Grocery", 60, 80, 50, "🍚"),
    ("Sugar", "Local", "Grocery", 35, 45, 50, "🧂"),
    ("Cooking Oil", "Local", "Grocery", 110, 140, 50, "🫗"),
    ("Tata Salt", "Tata", "Grocery", 20, 28, 50, "🧂"),
    ("Aashirvaad Atta", "Aashirvaad", "Grocery", 220, 280, 50, "🌾"),
    ("Maggi Noodles", "Maggi", "Grocery", 10, 15, 50, "🍜"),

    # SNACKS

    ("Chocolate", "Local", "Snacks", 25, 40, 50, "🍫"),
    ("Biscuits", "Local", "Snacks", 18, 25, 50, "🍪"),
    ("Britannia Good Day", "Britannia", "Snacks", 22, 30, 50, "🍪"),
    ("Cadbury Dairy Milk", "Cadbury", "Snacks", 38, 50, 50, "🍫"),

    # BEVERAGES

    ("Coffee", "Local", "Beverages", 130, 180, 50, "☕"),
    ("Tea", "Local", "Beverages", 80, 110, 50, "🍵"),
    ("Juice", "Local", "Beverages", 40, 60, 50, "🧃"),
    ("Nescafe Classic", "Nescafe", "Beverages", 150, 199, 50, "☕"),

    # CLOTHING

    ("Nike Sports T-Shirt", "Nike", "Clothing", 900, 1499, 50, "👕"),
    ("Adidas Polo T-Shirt", "Adidas", "Clothing", 800, 1299, 50, "👕"),
    ("Puma Cotton T-Shirt", "Puma", "Clothing", 650, 999, 50, "👕"),
    ("Levis Slim Fit Jeans", "Levis", "Clothing", 1600, 2499, 50, "👖"),
    ("H&M Casual Shirt", "H&M", "Clothing", 1000, 1599, 50, "👔"),
    ("Zara Denim Jacket", "Zara", "Clothing", 2300, 3499, 50, "🧥"),
    ("Nike Sports Hoodie", "Nike", "Clothing", 1900, 2999, 50, "🧥"),
    ("Adidas Track Pants", "Adidas", "Clothing", 1300, 1999, 50, "👖"),
    ("Levis Denim Shorts", "Levis", "Clothing", 900, 1499, 50, "🩳"),
    ("Puma Sports Jacket", "Puma", "Clothing", 1800, 2799, 50, "🧥"),

    # FOOTWEAR

    ("Nike Air Force 1", "Nike", "Footwear", 5000, 7499, 50, "👟"),
    ("Nike Air Max", "Nike", "Footwear", 6000, 8999, 50, "👟"),
    ("Adidas Superstar", "Adidas", "Footwear", 4000, 5999, 50, "👟"),
    ("Adidas Ultraboost", "Adidas", "Footwear", 9000, 12999, 50, "👟"),
    ("Puma Running Shoes", "Puma", "Footwear", 2200, 3499, 50, "👟"),
    ("Reebok Classic Shoes", "Reebok", "Footwear", 1900, 2999, 50, "👟"),
    ("Campus Running Shoes", "Campus", "Footwear", 900, 1499, 50, "👟"),
    ("Bata Formal Shoes", "Bata", "Footwear", 1300, 1999, 50, "👞"),
    ("Woodland Leather Boots", "Woodland", "Footwear", 3000, 4499, 50, "🥾"),
    ("Crocs Classic Clogs", "Crocs", "Footwear", 1900, 2999, 50, "👡"),

    # ACCESSORIES

    ("Fastrack Analog Watch", "Fastrack", "Accessories", 1300, 1999, 50, "⌚"),
    ("Casio Digital Watch", "Casio", "Accessories", 2000, 2999, 50, "⌚"),
    ("Ray-Ban Sunglasses", "Ray-Ban", "Accessories", 4000, 5999, 50, "🕶️"),
    ("Wildcraft Backpack", "Wildcraft", "Accessories", 900, 1499, 50, "🎒"),
    ("Puma Sports Cap", "Puma", "Accessories", 450, 799, 50, "🧢"),
    ("Levis Leather Wallet", "Levis", "Accessories", 600, 999, 50, "👝")
]


# ==========================================
# DATABASE MIGRATION
# ==========================================

def add_column(conn, table, column, datatype):

    columns = [
        row[1]
        for row in conn.execute(
            f"PRAGMA table_info({table})"
        ).fetchall()
    ]

    if column not in columns:

        conn.execute(
            f"ALTER TABLE {table} "
            f"ADD COLUMN {column} {datatype}"
        )


# ==========================================
# CREATE DATABASE
# ==========================================

def create_database():

    with connect_db() as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE COLLATE NOCASE NOT NULL,
                brand TEXT NOT NULL,
                category TEXT NOT NULL,
                purchase_price REAL,
                price REAL NOT NULL,
                stock INTEGER NOT NULL DEFAULT 0,
                sold INTEGER NOT NULL DEFAULT 0,
                emoji TEXT DEFAULT '📦',
                image TEXT DEFAULT ''
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS bills (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                invoice_number TEXT UNIQUE NOT NULL,
                customer_name TEXT NOT NULL,
                date_time TEXT NOT NULL,
                total_amount REAL NOT NULL,
                mobile TEXT,
                payment TEXT,
                subtotal REAL,
                discount REAL,
                gst REAL,
                total_cost REAL,
                profit REAL
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS bill_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                invoice_number TEXT NOT NULL,
                product_id INTEGER NOT NULL,
                product_name TEXT NOT NULL,
                brand TEXT NOT NULL,
                quantity INTEGER NOT NULL,
                price REAL NOT NULL,
                total REAL NOT NULL,
                purchase_price REAL,
                discount REAL,
                profit REAL
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS stock_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_name TEXT NOT NULL,
                action TEXT NOT NULL,
                quantity INTEGER NOT NULL,
                date_time TEXT NOT NULL
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS app_settings (
                name TEXT PRIMARY KEY,
                value TEXT
            )
        """)

        # Upgrade old database without deleting records

        add_column(
            conn, "products",
            "purchase_price", "REAL"
        )

        for column, datatype in [

            ("operator", "TEXT"),
            ("mobile", "TEXT"),
            ("payment", "TEXT"),
            ("subtotal", "REAL"),
            ("discount", "REAL"),
            ("gst", "REAL"),
            ("total_cost", "REAL"),
            ("profit", "REAL")

        ]:

            add_column(
                conn, "bills",
                column, datatype
            )

        for column in [
            "purchase_price",
            "discount",
            "profit"
        ]:

            add_column(
                conn, "bill_items",
                column, "REAL"
            )

        seeded = conn.execute("""
            SELECT value FROM app_settings
            WHERE name = 'products_initialized'
        """).fetchone()

        if seeded is None:

            conn.executemany("""
                INSERT OR IGNORE INTO products
                (
                    name, brand, category,
                    purchase_price, price,
                    stock, emoji
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, default_products)

            conn.execute("""
                INSERT INTO app_settings
                (name, value)
                VALUES ('products_initialized', 'yes')
            """)


create_database()


# ==========================================
# DATABASE FUNCTIONS
# ==========================================

def get_products():

    with connect_db() as conn:

        return pd.read_sql_query(
            "SELECT * FROM products ORDER BY id",
            conn
        )


def get_bills():

    if role == "Staff":
        with connect_db() as conn:
            return pd.read_sql_query("SELECT id AS ID, invoice_number AS Invoice, customer_name AS Customer, date_time AS 'Date & Time', payment AS Payment, subtotal AS Subtotal, discount AS Discount, gst AS GST, total_amount AS 'Total Amount' FROM bills WHERE operator=? ORDER BY id DESC", conn, params=(username,))

    with connect_db() as conn:

        return pd.read_sql_query("""
            SELECT
                id AS ID,
                invoice_number AS Invoice,
                customer_name AS Customer,
                date_time AS 'Date & Time',
                payment AS Payment,
                subtotal AS Subtotal,
                discount AS Discount,
                gst AS GST,
                total_cost AS Cost,
                total_amount AS 'Total Amount',
                profit AS 'Profit / Loss'
            FROM bills
            ORDER BY id DESC
        """, conn)


def get_bill_items(invoice):

    if role == "Staff":
        with connect_db() as conn:
            return pd.read_sql_query("SELECT product_name AS Product, brand AS Brand, quantity AS Quantity, price AS 'Selling Price', total AS Total, discount AS Discount FROM bill_items WHERE invoice_number=? AND EXISTS (SELECT 1 FROM bills WHERE invoice_number=? AND operator=?)", conn, params=(invoice, invoice, username))

    with connect_db() as conn:

        return pd.read_sql_query("""
            SELECT
                product_name AS Product,
                brand AS Brand,
                quantity AS Quantity,
                purchase_price AS 'Purchase Price',
                price AS 'Selling Price',
                total AS Total,
                discount AS Discount,
                profit AS 'Profit / Loss'
            FROM bill_items
            WHERE invoice_number = ?
        """, conn, params=(invoice,))


def get_stock_history():

    with connect_db() as conn:

        return pd.read_sql_query("""
            SELECT
                product_name AS Product,
                action AS Action,
                quantity AS Quantity,
                date_time AS 'Date & Time'
            FROM stock_history
            ORDER BY id DESC
        """, conn)


def get_profit_report():

    with connect_db() as conn:

        return pd.read_sql_query("""
            SELECT
                product_name AS Product,
                SUM(quantity) AS 'Units Sold',
                SUM(total - discount) AS Revenue,
                SUM(purchase_price * quantity) AS Cost,
                SUM(profit) AS 'Profit / Loss'
            FROM bill_items
            WHERE profit IS NOT NULL
            GROUP BY product_id, product_name
            ORDER BY SUM(profit) DESC
        """, conn)


def save_image(upload):

    if role not in ("Admin", "Guest"):
        raise PermissionError("Access denied")
    if upload is None:
        return ""

    filename = uuid4().hex + ".jpg"

    with Image.open(upload) as img:

        img = img.convert("RGB")
        img.thumbnail((800, 800))
        img.save(IMAGE_DIR / filename)

    return filename


def add_product(
    name, brand, category,
    purchase_price, price,
    stock, emoji, image
):

    if role not in ("Admin", "Guest"):
        raise PermissionError("Access denied")
    with connect_db() as conn:

        conn.execute("""
            INSERT INTO products
            (
                name, brand, category,
                purchase_price, price,
                stock, emoji, image
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            name, brand, category,
            purchase_price, price,
            stock, emoji, image
        ))

        conn.execute("""
            INSERT INTO stock_history
            (
                product_name, action,
                quantity, date_time
            )
            VALUES (?, ?, ?, ?)
        """, (
            name, "New Product",
            stock, current_time()
        ))


def update_product(
    pid, name, brand, category,
    purchase_price, price, image
):

    if role not in ("Admin", "Guest"):
        raise PermissionError("Access denied")
    with connect_db() as conn:

        conn.execute("""
            UPDATE products
            SET name = ?,
                brand = ?,
                category = ?,
                purchase_price = ?,
                price = ?,
                image = ?
            WHERE id = ?
        """, (
            name, brand, category,
            purchase_price, price,
            image, pid
        ))


def restock_product(pid, quantity):

    if role not in ("Admin", "Guest"):
        raise PermissionError("Access denied")
    with connect_db() as conn:

        conn.execute("BEGIN IMMEDIATE")

        product = conn.execute("""
            SELECT name FROM products
            WHERE id = ?
        """, (pid,)).fetchone()

        if product is None:
            raise ValueError("Product not found.")

        conn.execute("""
            UPDATE products
            SET stock = stock + ?
            WHERE id = ?
        """, (quantity, pid))

        conn.execute("""
            INSERT INTO stock_history
            (
                product_name, action,
                quantity, date_time
            )
            VALUES (?, ?, ?, ?)
        """, (
            product[0],
            "Restock",
            quantity,
            current_time()
        ))


# ==========================================
# SAVE BILL WITH PROFIT AND LOSS
# ==========================================

def save_bill(bill):

    with connect_db() as conn:

        conn.execute("BEGIN IMMEDIATE")

        conn.execute("""
            INSERT INTO bills
            (
                invoice_number,
                customer_name,
                date_time,
                total_amount,
                mobile,
                payment,
                subtotal,
                discount,
                gst,
                total_cost,
                profit
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            bill["number"],
            bill["customer"],
            bill["date"],
            bill["total"],
            bill["mobile"],
            bill["payment"],
            bill["subtotal"],
            bill["discount"],
            bill["gst"],
            bill["cost"],
            bill["profit"]
        ))
        conn.execute("UPDATE bills SET operator=? WHERE invoice_number=?", (username, bill["number"]))

        for item in bill["items"]:

            result = conn.execute("""
                UPDATE products
                SET stock = stock - ?,
                    sold = sold + ?
                WHERE id = ?
                AND stock >= ?
                AND price = ?
                AND purchase_price = ?
            """, (
                item["Quantity"],
                item["Quantity"],
                item["ID"],
                item["Quantity"],
                item["Price"],
                item["Purchase Price"]
            ))

            if result.rowcount != 1:

                raise ValueError(
                    f"Stock or price changed for "
                    f"{item['Product']}. Try again."
                )

            conn.execute("""
                INSERT INTO bill_items
                (
                    invoice_number,
                    product_id,
                    product_name,
                    brand,
                    quantity,
                    price,
                    total,
                    purchase_price,
                    discount,
                    profit
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                bill["number"],
                item["ID"],
                item["Product"],
                item["Brand"],
                item["Quantity"],
                item["Price"],
                item["Total"],
                item["Purchase Price"],
                item["Discount"],
                item["Profit"]
            ))

            conn.execute("""
                INSERT INTO stock_history
                (
                    product_name,
                    action,
                    quantity,
                    date_time
                )
                VALUES (?, ?, ?, ?)
            """, (
                item["Product"],
                "Sold",
                -item["Quantity"],
                bill["date"]
            ))


# ==========================================
# PREMIUM DARK DESIGN
# ==========================================

st.markdown("""
<style>

.stApp {
    background: #0b0c10;
    color: white;
}

[data-testid="stHeader"] {
    background: #0b0c10;
}

.block-container {
    padding-top: 4rem !important;
    padding-bottom: 2rem !important;
    max-width: 1800px;
}

h1, h2, h3 {
    color: white !important;
}

[data-testid="stMetric"] {
    background: #181922;
    border: 1px solid #30313b;
    border-radius: 14px;
    padding: 20px;
}

[data-testid="stMetricValue"] {
    color: white;
}

[data-testid="stMetricLabel"] {
    color: #a1a1aa;
}

.stButton > button,
.stDownloadButton > button {
    width: 100%;
    background: #23242e;
    color: white;
    border: 1px solid #353643;
    border-radius: 9px;
    min-height: 40px;
}

.stButton > button:hover {
    background: #4f46e5;
    color: white;
    border-color: #818cf8;
}

.stButton > button[kind="primary"],
.stFormSubmitButton > button[kind="primary"] {
    background: #4f46e5;
    color: white;
    font-weight: bold;
    border: none;
}

.stButton > button:disabled {
    opacity: 0.4;
}

.logo-title {
    font-size: 36px;
    font-weight: 900;
    letter-spacing: 3px;
    color: white;
}

.logo-subtitle {
    font-size: 12px;
    color: #818cf8;
    letter-spacing: 2px;
}

.product-image {
    height: 125px;
    background: linear-gradient(
        135deg, #303144, #181922
    );
    border-radius: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-direction: column;
}

.product-emoji {
    font-size: 58px;
}

.product-name {
    font-size: 15px;
    font-weight: bold;
    min-height: 44px;
    color: white;
}

.product-brand {
    font-size: 12px;
    color: #a1a1aa;
}

.product-price {
    font-size: 21px;
    font-weight: bold;
    color: white;
}

.total-box {
    background: #181922;
    padding: 20px;
    border: 1px solid #353643;
    border-radius: 12px;
}

.total-price {
    color: #4ade80;
    font-size: 32px;
    font-weight: 900;
}

.finance-card {
    background: #181922;
    padding: 20px;
    border: 1px solid #353643;
    border-radius: 14px;
    min-height: 115px;
}

.finance-label {
    color: #a1a1aa;
    font-size: 14px;
}

.finance-value {
    font-size: 27px;
    font-weight: 900;
    margin-top: 12px;
}

[data-testid="stImage"] img {
    height: 125px !important;
    width: 100% !important;
    object-fit: contain;
    border-radius: 12px;
    background: #181922;
}

hr {
    border-color: #30313b;
}

#MainMenu {
    visibility: hidden;
}

footer {
    visibility: hidden;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# HTML FUNCTION
# Prevent HTML code appearing on screen
# ==========================================

def html(content):

    st.markdown(
        "".join(
            line.strip()
            for line in content.splitlines()
        ),
        unsafe_allow_html=True
    )


def finance_card(label, value, color):

    html(f"""
        <div class="finance-card">
            <div class="finance-label">
                {escape(label)}
            </div>
            <div class="finance-value"
                 style="color:{color};">
                {escape(str(value))}
            </div>
        </div>
    """)


# ==========================================
# SESSION STATE
# ==========================================

defaults = {

    "rn_cart": {},
    "rn_invoice": None,
    "rn_page": "Checkout",
    "rn_customer": "",
    "rn_mobile": "",
    "rn_discount": 0,
    "rn_gst": 5,
    "rn_payment": "Cash",
    "rn_message": ""
}

for key, value in defaults.items():

    if key not in st.session_state:

        st.session_state[key] = value


for key in [
    "rn_customer",
    "rn_mobile",
    "rn_discount",
    "rn_gst",
    "rn_payment"
]:

    st.session_state[key] = st.session_state[key]


# ==========================================
# CART FUNCTIONS
# ==========================================

def add_to_cart(pid):

    if st.session_state.rn_invoice is not None:
        return

    with connect_db() as conn:

        product = conn.execute("""
            SELECT stock FROM products
            WHERE id = ?
        """, (pid,)).fetchone()

    if product is None:
        return

    cart = st.session_state.rn_cart

    qty = cart.get(pid, 0)

    if qty < product[0]:

        cart[pid] = qty + 1

    else:

        st.session_state.rn_message = (
            "Not enough stock available."
        )


def decrease_cart(pid):

    cart = st.session_state.rn_cart

    if pid in cart:

        if cart[pid] > 1:

            cart[pid] -= 1

        else:

            del cart[pid]


def remove_cart(pid):

    st.session_state.rn_cart.pop(pid, None)


def clear_cart():

    st.session_state.rn_cart = {}


def new_bill():

    st.session_state.rn_cart = {}
    st.session_state.rn_invoice = None
    st.session_state.rn_customer = ""
    st.session_state.rn_mobile = ""
    st.session_state.rn_discount = 0
    st.session_state.rn_gst = 5
    st.session_state.rn_payment = "Cash"


def change_page(page):

    st.session_state.rn_page = page


# ==========================================
# LOAD PRODUCTS
# ==========================================

product_df = get_products()

products = {

    int(row["id"]): row.to_dict()

    for _, row in product_df.iterrows()
}

categories = sorted(
    product_df["category"].unique().tolist()
)

brands = sorted(
    product_df["brand"].unique().tolist()
)


# ==========================================
# PRODUCT IMAGE
# ==========================================

def show_image(product):

    image_name = product["image"]

    if image_name:

        path = IMAGE_DIR / Path(image_name).name

        if path.exists():

            st.image(
                str(path),
                use_container_width=True
            )

            return

    filename = product["name"].lower().replace(
        " ", "_"
    )

    if Path(filename).name == filename:

        for extension in [
            ".jpg", ".jpeg", ".png", ".webp"
        ]:

            path = IMAGE_DIR / (
                filename + extension
            )

            if path.exists():

                st.image(
                    str(path),
                    use_container_width=True
                )

                return

    html(f"""
        <div class="product-image">
            <div class="product-emoji">
                {escape(product["emoji"] or "📦")}
            </div>
            <div class="product-brand">
                {escape(product["brand"])}
            </div>
        </div>
    """)


def show_stock(stock):

    if stock == 0:

        color = "#f87171"
        message = "Out of Stock"

    elif stock <= 5:

        color = "#fbbf24"
        message = f"Low Stock: {stock}"

    else:

        color = "#4ade80"
        message = f"In Stock: {stock}"

    html(f"""
        <div style="color:{color};
                    font-size:13px;
                    font-weight:bold;">
            ● {message}
        </div>
    """)


# ==========================================
# PDF INVOICE
# ==========================================

def create_pdf(bill):

    buffer = BytesIO()

    pdf = canvas.Canvas(
        buffer,
        pagesize=A4
    )

    pdf.setTitle("RetailNex Invoice")

    pdf.setFillColorRGB(0.30, 0.27, 0.90)

    pdf.rect(
        0, 745, 595, 97,
        fill=1, stroke=0
    )

    pdf.setFillColorRGB(1, 1, 1)
    pdf.setFont("Helvetica-Bold", 28)

    pdf.drawCentredString(
        297, 800, "RETAILNEX"
    )

    pdf.setFont("Helvetica", 12)

    pdf.drawCentredString(
        297, 775,
        "Smart Billing. Smarter Inventory."
    )

    pdf.setFillColorRGB(0, 0, 0)

    pdf.drawString(
        40, 720,
        f"Invoice: {bill['number']}"
    )

    pdf.drawString(
        40, 700,
        f"Customer: {bill['customer'][:60]}"
    )

    pdf.drawString(
        40, 680,
        f"Mobile: {bill['mobile']}"
    )

    pdf.drawString(
        40, 660,
        f"Date: {bill['date']}"
    )

    pdf.drawString(
        40, 640,
        f"Payment: {bill['payment']}"
    )

    def table_header(y):

        pdf.setFont("Helvetica-Bold", 11)

        pdf.drawString(40, y, "Product")
        pdf.drawString(270, y, "Qty")
        pdf.drawString(330, y, "Price")
        pdf.drawString(450, y, "Total")

        pdf.line(40, y - 10, 555, y - 10)

        pdf.setFont("Helvetica", 10)

        return y - 30

    y = table_header(610)

    for item in bill["items"]:

        if y < 70:

            pdf.showPage()
            y = table_header(790)

        name = item["Product"]

        while pdf.stringWidth(
            name, "Helvetica", 10
        ) > 215:

            name = name[:-1]

        pdf.drawString(
            40, y, name
        )

        pdf.drawString(
            270, y,
            str(item["Quantity"])
        )

        pdf.drawString(
            330, y,
            f"Rs. {item['Price']:.2f}"
        )

        pdf.drawString(
            450, y,
            f"Rs. {item['Total']:.2f}"
        )

        y -= 22

    if y < 190:

        pdf.showPage()
        y = 780

    pdf.line(40, y, 555, y)

    y -= 25

    pdf.setFont("Helvetica", 12)

    pdf.drawString(
        310, y,
        f"Subtotal: Rs. {bill['subtotal']:.2f}"
    )

    y -= 25

    pdf.drawString(
        310, y,
        f"Discount: Rs. {bill['discount']:.2f}"
    )

    y -= 25

    pdf.drawString(
        310, y,
        f"GST: Rs. {bill['gst']:.2f}"
    )

    y -= 30

    pdf.setFont("Helvetica-Bold", 15)

    pdf.drawString(
        310, y,
        f"Total: Rs. {bill['total']:.2f}"
    )

    y -= 40

    pdf.setFont("Helvetica", 12)

    pdf.drawCentredString(
        297, y,
        "Thank you for shopping with RetailNex!"
    )

    pdf.save()

    return buffer.getvalue()


# ==========================================
# MAIN HEADER
# ==========================================

a, b = st.columns([4, 1])

with a:

    html("""
        <div class="logo-title">
            🛍️ RETAILNEX
        </div>
        <div class="logo-subtitle">
            SMART BILLING • INVENTORY • PROFIT MANAGEMENT
        </div>
    """)

with b:

    st.caption(current_time())
    st.write(f"👤 {role} | {username}")
    st.button("Logout", on_click=logout)
    if role == "Guest":
        st.caption("Isolated demo data")

st.divider()


# ==========================================
# NAVIGATION
# ==========================================

navigation = [

    ("🛒 Checkout", "Checkout"),
    ("📊 Dashboard", "Dashboard"),
    ("📦 Inventory", "Inventory"),
    ("💰 Profit & Loss", "Profit & Loss"),
    ("🧾 Transactions", "Transactions"),
    ("📋 Products", "Products")
]

if role == "Staff":
    navigation = [entry for entry in navigation if entry[1] in ("Checkout", "Transactions", "Products")]
elif role == "Admin":
    navigation.append(("👥 Employees", "Employees"))
if st.session_state.rn_page not in [page for _, page in navigation]:
    st.session_state.rn_page = "Checkout"

columns = st.columns(len(navigation))

for column, (label, page) in zip(
    columns, navigation
):

    with column:

        st.button(
            label,
            key=f"nav_{page}",
            on_click=change_page,
            args=(page,),
            type=(
                "primary"
                if st.session_state.rn_page == page
                else "secondary"
            )
        )

st.divider()

if st.session_state.rn_message:

    st.info(st.session_state.rn_message)

    st.session_state.rn_message = ""


# ==========================================
# CHECKOUT PAGE
# ==========================================

if st.session_state.rn_page == "Checkout":

    cart = st.session_state.rn_cart

    locked = (
        st.session_state.rn_invoice is not None
    )

    left, right = st.columns([2.4, 1])

    # PRODUCT CATALOGUE

    with left:

        st.subheader("Product Catalogue")

        search = st.text_input(
            "Search Products",
            placeholder="🔍 Search product or brand...",
            label_visibility="collapsed"
        )

        a, b = st.columns(2)

        with a:

            category = st.selectbox(
                "Category",
                ["All"] + categories
            )

        filtered = product_df.copy()

        if category != "All":

            filtered = filtered[
                filtered["category"] == category
            ]

        available_brands = sorted(
            filtered["brand"].unique().tolist()
        )

        with b:

            brand = st.selectbox(
                "Brand",
                ["All"] + available_brands,
                key=f"brand_{category}"
            )

        if brand != "All":

            filtered = filtered[
                filtered["brand"] == brand
            ]

        if search:

            filtered = filtered[
                filtered["name"].str.contains(
                    search,
                    case=False,
                    regex=False
                )
                |
                filtered["brand"].str.contains(
                    search,
                    case=False,
                    regex=False
                )
            ]

        st.caption(
            f"{len(filtered)} products available"
        )

        records = filtered.to_dict("records")

        with st.container(height=680):

            if not records:

                st.info("No products found.")

            for start in range(0, len(records), 4):

                cols = st.columns(4)

                for col, product in zip(
                    cols,
                    records[start:start + 4]
                ):

                    pid = int(product["id"])
                    stock = int(product["stock"])

                    with col:

                        with st.container(border=True):

                            show_image(product)

                            html(f"""
                                <div class="product-name">
                                    {escape(product["name"])}
                                </div>
                                <div class="product-brand">
                                    {escape(product["brand"])}
                                    | {escape(product["category"])}
                                </div>
                                <div class="product-price">
                                    {money(product["price"])}
                                </div>
                            """)

                            show_stock(stock)

                            st.caption(
                                f"Sold: {product['sold']} units"
                            )

                            st.button(
                                "Out of Stock"
                                if stock == 0
                                else "+ Add to Cart",
                                key=f"add_{pid}",
                                on_click=add_to_cart,
                                args=(pid,),
                                disabled=(
                                    locked
                                    or stock == 0
                                    or cart.get(pid, 0) >= stock
                                )
                            )

    # SHOPPING CART

    with right:

        with st.container(border=True):

            a, b = st.columns([3, 1])

            with a:

                st.subheader(
                    f"Cart ({sum(cart.values())})"
                )

            with b:

                st.button(
                    "Clear",
                    on_click=clear_cart,
                    disabled=locked
                )

            st.text_input(
                "Customer Name",
                key="rn_customer",
                placeholder="Enter customer name",
                disabled=locked
            )

            st.text_input(
                "Mobile Number",
                key="rn_mobile",
                placeholder="Optional",
                max_chars=10,
                disabled=locked
            )

            st.divider()

            if locked:

                for item in st.session_state.rn_invoice["items"]:

                    st.write(
                        f"**{item['Product']}** "
                        f"× {item['Quantity']}"
                    )

                    st.caption(
                        money(item["Total"])
                    )

            elif not cart:

                st.info("🛒 Your cart is empty")

            else:

                with st.container(height=250):

                    for pid, qty in list(cart.items()):

                        if pid not in products:

                            st.warning("Product unavailable.")

                            st.button(
                                "Remove",
                                key=f"missing_{pid}",
                                on_click=remove_cart,
                                args=(pid,)
                            )

                            continue

                        product = products[pid]

                        a, b = st.columns([4, 1])

                        with a:

                            st.write(
                                f"**{product['emoji']} "
                                f"{product['name']}**"
                            )

                            st.caption(product["brand"])

                        with b:

                            st.button(
                                "×",
                                key=f"remove_{pid}",
                                on_click=remove_cart,
                                args=(pid,)
                            )

                        c1, c2, c3, c4 = st.columns(
                            [1, 1, 1, 2]
                        )

                        with c1:

                            st.button(
                                "−",
                                key=f"minus_{pid}",
                                on_click=decrease_cart,
                                args=(pid,)
                            )

                        with c2:

                            st.write(qty)

                        with c3:

                            st.button(
                                "+",
                                key=f"plus_{pid}",
                                on_click=add_to_cart,
                                args=(pid,),
                                disabled=(
                                    qty >= product["stock"]
                                )
                            )

                        with c4:

                            st.write(
                                money(product["price"] * qty)
                            )

                        st.divider()

            # BILL CALCULATION

            subtotal = round(sum(

                products[pid]["price"] * qty

                for pid, qty in cart.items()

                if pid in products

            ), 2)

            a, b = st.columns(2)

            with a:

                discount_percent = st.number_input(
                    "Discount (%)",
                    min_value=0,
                    max_value=50,
                    step=1,
                    key="rn_discount",
                    disabled=locked
                )

            with b:

                gst_percent = st.selectbox(
                    "GST (%)",
                    [0, 5, 12, 18, 28],
                    key="rn_gst",
                    disabled=locked
                )

            payment = st.selectbox(
                "Payment Method",
                ["Cash", "UPI", "Card"],
                key="rn_payment",
                disabled=locked
            )

            discount = round(
                subtotal * discount_percent / 100,
                2
            )

            gst = round(
                (subtotal - discount)
                * gst_percent / 100,
                2
            )

            total = round(
                subtotal - discount + gst,
                2
            )

            if locked:

                saved = st.session_state.rn_invoice

                subtotal = saved["subtotal"]
                discount = saved["discount"]
                gst = saved["gst"]
                total = saved["total"]

            st.divider()

            st.write(
                f"Subtotal: {money(subtotal)}"
            )

            st.write(
                f"Discount: -{money(discount)}"
            )

            st.write(
                f"GST: {money(gst)}"
            )

            html(f"""
                <div class="total-box">
                    <div class="product-brand">
                        TOTAL AMOUNT
                    </div>
                    <div class="total-price">
                        {money(total)}
                    </div>
                </div>
            """)

            # GENERATE BILL

            if st.button(
                "💳 Generate Bill",
                type="primary",
                disabled=locked
            ):

                customer = (
                    st.session_state.rn_customer.strip()
                )

                mobile = st.session_state.rn_mobile

                if not customer:

                    st.warning("Enter customer name.")

                elif not cart:

                    st.warning("Add products first.")

                elif mobile and (
                    not mobile.isdigit()
                    or len(mobile) != 10
                ):

                    st.warning(
                        "Enter valid mobile number."
                    )

                elif any(
                    pid not in products
                    or qty > products[pid]["stock"]
                    for pid, qty in cart.items()
                ):

                    st.error("Insufficient stock.")

                elif any(
                    pd.isna(products[pid]["purchase_price"])
                    for pid in cart
                ):

                    st.error(
                        "Purchase price is missing. "
                        "Set it in Inventory > Edit Product."
                    )

                else:

                    items = []
                    total_cost = 0

                    allocated_discount = 0
                    running_total = 0

                    cart_items = list(cart.items())

                    for index, (pid, qty) in enumerate(
                        cart_items
                    ):

                        product = products[pid]

                        item_total = round(
                            product["price"] * qty,
                            2
                        )

                        purchase_price = float(
                            product["purchase_price"]
                        )

                        item_cost = round(
                            purchase_price * qty,
                            2
                        )

                        running_total += item_total

                        # Distribute bill discount among items

                        if index == len(cart_items) - 1:

                            item_discount = round(
                                discount - allocated_discount,
                                2
                            )

                        elif subtotal > 0:

                            cumulative_discount = round(
                                discount * running_total
                                / subtotal,
                                2
                            )

                            item_discount = round(
                                cumulative_discount
                                - allocated_discount,
                                2
                            )

                        else:

                            item_discount = 0

                        allocated_discount += item_discount

                        item_profit = round(
                            item_total
                            - item_discount
                            - item_cost,
                            2
                        )

                        total_cost += item_cost

                        items.append({

                            "ID": pid,

                            "Product": product["name"],

                            "Brand": product["brand"],

                            "Quantity": qty,

                            "Purchase Price": purchase_price,

                            "Price": product["price"],

                            "Total": item_total,

                            "Discount": item_discount,

                            "Profit": item_profit
                        })

                    total_cost = round(total_cost, 2)

                    # GST is not counted as profit

                    profit = round(
                        subtotal - discount - total_cost,
                        2
                    )

                    bill = {

                        "number": (
                            "RN-" +
                            uuid4().hex[:12].upper()
                        ),

                        "customer": customer,

                        "mobile": mobile or "Not provided",

                        "date": current_time(),

                        "payment": payment,

                        "subtotal": subtotal,

                        "discount": discount,

                        "gst": gst,

                        "total": total,

                        "cost": total_cost,

                        "profit": profit,

                        "items": items
                    }

                    try:

                        save_bill(bill)

                    except (sqlite3.Error, ValueError) as error:

                        st.error(str(error))

                    else:

                        st.session_state.rn_invoice = bill

                        st.rerun()

            # INVOICE DOWNLOAD

            if locked:

                bill = st.session_state.rn_invoice

                st.success(
                    "Bill saved and stock updated!"
                )

                st.caption(bill["number"])

                st.download_button(
                    "📥 Download PDF Invoice",
                    create_pdf(bill),
                    file_name=bill["number"] + ".pdf",
                    mime="application/pdf"
                )

                st.button(
                    "🔄 Start New Bill",
                    on_click=new_bill
                )


# ==========================================
# FINANCIAL CALCULATIONS
# ==========================================

def financial_summary():

    bills = get_bills()

    known = bills[
        bills["Profit / Loss"].notna()
    ].copy()

    revenue = float(
        (
            known["Subtotal"]
            - known["Discount"]
        ).sum()
    )

    cost = float(
        known["Cost"].sum()
    )

    with connect_db() as conn:

        items = pd.read_sql_query("""
            SELECT profit
            FROM bill_items
            WHERE profit IS NOT NULL
        """, conn)

    gross_profit = float(
        items.loc[
            items["profit"] > 0,
            "profit"
        ].sum()
    )

    gross_loss = abs(float(
        items.loc[
            items["profit"] < 0,
            "profit"
        ].sum()
    ))

    net_result = round(
        revenue - cost,
        2
    )

    margin = (
        net_result / revenue * 100
        if revenue > 0
        else 0
    )

    return {

        "revenue": revenue,

        "cost": cost,

        "profit": gross_profit,

        "loss": gross_loss,

        "net": net_result,

        "margin": margin,

        "unknown": len(bills) - len(known)
    }


# ==========================================
# DASHBOARD PAGE
# ==========================================

if st.session_state.rn_page == "Dashboard":

    st.header("📊 Business Dashboard")

    bills = get_bills()

    finance = financial_summary()

    total_sales = bills["Total Amount"].sum()

    total_stock = int(
        product_df["stock"].sum()
    )

    total_sold = int(
        product_df["sold"].sum()
    )

    low_stock = len(
        product_df[
            (product_df["stock"] > 0)
            & (product_df["stock"] <= 5)
        ]
    )

    out_of_stock = len(
        product_df[product_df["stock"] == 0]
    )

    a, b, c, d = st.columns(4)

    a.metric(
        "Total Products",
        len(product_df)
    )

    b.metric(
        "Total Bill Amount",
        money(total_sales)
    )

    c.metric(
        "Total Bills",
        len(bills)
    )

    d.metric(
        "Units Sold",
        total_sold
    )

    a, b, c, d = st.columns(4)

    a.metric(
        "Available Stock",
        total_stock
    )

    b.metric(
        "Low Stock",
        low_stock
    )

    c.metric(
        "Out of Stock",
        out_of_stock
    )

    d.metric(
        "Stock Retail Value",
        money(
            (
                product_df["stock"]
                * product_df["price"]
            ).sum()
        )
    )

    st.divider()

    # PROFIT AND LOSS DASHBOARD

    st.subheader("💰 Profit & Loss Overview")

    a, b, c, d = st.columns(4)

    with a:

        finance_card(
            "Sales Revenue (Excl. GST)",
            money(finance["revenue"]),
            "#818cf8"
        )

    with b:

        finance_card(
            "Cost of Goods Sold",
            money(finance["cost"]),
            "#fbbf24"
        )

    with c:

        finance_card(
            "Profit on Profitable Items",
            money(finance["profit"]),
            "#4ade80"
        )

    with d:

        finance_card(
            "Loss on Loss-making Items",
            money(finance["loss"]),
            "#f87171"
        )

    a, b = st.columns(2)

    with a:

        finance_card(
            "Gross Profit"
            if finance["net"] >= 0
            else "Gross Loss",

            money(abs(finance["net"])),

            "#4ade80"
            if finance["net"] >= 0
            else "#f87171"
        )

    with b:

        finance_card(
            "Gross Profit Margin",

            f"{finance['margin']:.2f}%",

            "#4ade80"
            if finance["margin"] >= 0
            else "#f87171"
        )

    if finance["unknown"]:

        st.warning(
            f"{finance['unknown']} older bills have "
            "unknown purchase costs and are excluded "
            "from profit calculations."
        )

    st.divider()

    a, b = st.columns(2)

    with a:

        st.subheader("Revenue vs Cost")

        chart = pd.DataFrame({

            "Type": [
                "Revenue",
                "Cost",
                "Profit",
                "Loss"
            ],

            "Amount": [

                finance["revenue"],
                finance["cost"],
                finance["profit"],
                finance["loss"]
            ]
        })

        st.bar_chart(
            chart.set_index("Type"),
            color="#818cf8"
        )

    with b:

        st.subheader("Top Selling Products")

        top_products = product_df[
            product_df["sold"] > 0
        ].sort_values(
            "sold",
            ascending=False
        ).head(10)

        if top_products.empty:

            st.info("No product sales yet.")

        else:

            st.bar_chart(
                top_products.set_index("name")["sold"],
                color="#4ade80"
            )

    st.divider()

    a, b = st.columns(2)

    with a:

        st.subheader("Category-wise Stock")

        category_stock = product_df.groupby(
            "category"
        )["stock"].sum().reset_index()

        st.bar_chart(
            category_stock,
            x="category",
            y="stock",
            color="#818cf8"
        )

    with b:

        st.subheader("Sales Trend")

        if bills.empty:

            st.info("No sales available.")

        else:

            st.line_chart(
                bills.sort_values("ID")
                .set_index("ID")["Total Amount"],
                color="#4ade80"
            )

    st.subheader("Recent Transactions")

    st.dataframe(
        bills.head(5),
        hide_index=True,
        use_container_width=True
    )


# ==========================================
# INVENTORY PAGE
# ==========================================

elif st.session_state.rn_page == "Inventory":

    st.header("📦 Inventory Management")

    a, b, c, d = st.columns(4)

    a.metric(
        "Total Products",
        len(product_df)
    )

    b.metric(
        "Available Stock",
        int(product_df["stock"].sum())
    )

    c.metric(
        "Sold Quantity",
        int(product_df["sold"].sum())
    )

    d.metric(
        "Low Stock",
        len(product_df[
            (product_df["stock"] > 0)
            & (product_df["stock"] <= 5)
        ])
    )

    missing_cost = int(
        product_df["purchase_price"].isna().sum()
    )

    if missing_cost:

        st.warning(
            f"{missing_cost} products need a purchase price. "
            "Use Edit Product or Bulk Purchase Prices."
        )

    tabs = st.tabs([

        "📋 All Stock",
        "➕ Add Product",
        "📥 Restock",
        "✏️ Edit Product",
        "💵 Bulk Purchase Prices",
        "📜 Stock History"
    ])

    # ALL STOCK

    with tabs[0]:

        search = st.text_input(
            "Search Inventory"
        )

        a, b = st.columns(2)

        with a:

            category = st.selectbox(
                "Category",
                ["All"] + categories,
                key="inventory_category"
            )

        with b:

            status = st.selectbox(
                "Stock Status",
                [
                    "All",
                    "In Stock",
                    "Low Stock",
                    "Out of Stock"
                ]
            )

        df = product_df.copy()

        df["Status"] = df["stock"].apply(

            lambda x:

            "Out of Stock" if x == 0

            else "Low Stock" if x <= 5

            else "In Stock"
        )

        df["Unit Profit"] = (
            df["price"] - df["purchase_price"]
        )

        df["Stock Cost Value"] = (
            df["stock"] * df["purchase_price"]
        )

        if search:

            df = df[
                df["name"].str.contains(
                    search,
                    case=False,
                    regex=False
                )
                |
                df["brand"].str.contains(
                    search,
                    case=False,
                    regex=False
                )
            ]

        if category != "All":

            df = df[df["category"] == category]

        if status != "All":

            df = df[df["Status"] == status]

        df = df.rename(columns={

            "name": "Product",
            "brand": "Brand",
            "category": "Category",
            "purchase_price": "Purchase Price",
            "price": "Selling Price",
            "stock": "Available Stock",
            "sold": "Sold Quantity"
        })

        display_df = df[[

            "Product",
            "Brand",
            "Category",
            "Purchase Price",
            "Selling Price",
            "Available Stock",
            "Sold Quantity",
            "Unit Profit",
            "Stock Cost Value",
            "Status"
        ]]

        st.dataframe(
            display_df,
            hide_index=True,
            use_container_width=True
        )

        st.download_button(
            "📥 Download Inventory Report",
            display_df.to_csv(index=False),
            file_name="retailnex_inventory.csv",
            mime="text/csv"
        )

    # ADD PRODUCT

    with tabs[1]:

        st.subheader("Add New Product")

        with st.form("add_product_form"):

            a, b = st.columns(2)

            with a:

                name = st.text_input(
                    "Product Name"
                )

                brand = st.text_input(
                    "Brand Name"
                )

                category = st.selectbox(
                    "Product Category",
                    categories + ["New Category"]
                )

                custom_category = st.text_input(
                    "New Category Name"
                )

                emoji = st.selectbox(
                    "Product Icon",
                    [
                        "📦", "👕", "👖",
                        "👟", "🧥", "⌚",
                        "🍎", "🥛", "🍫",
                        "🎒", "🕶️", "🧴",
                        "📱", "💻", "🧃"
                    ]
                )

            with b:

                purchase_price = st.number_input(
                    "Purchase Price (₹)",
                    min_value=0.0,
                    step=10.0
                )

                price = st.number_input(
                    "Selling Price (₹)",
                    min_value=0.0,
                    step=10.0
                )

                stock = st.number_input(
                    "Opening Stock",
                    min_value=0,
                    value=10,
                    step=1
                )

                image = st.file_uploader(
                    "Upload Product Photo",
                    type=[
                        "jpg", "jpeg", "png", "webp"
                    ]
                )

            submitted = st.form_submit_button(
                "➕ Save Product",
                type="primary"
            )

            if submitted:

                final_category = (
                    custom_category.strip()
                    if category == "New Category"
                    else category
                )

                if (
                    not name.strip()
                    or not brand.strip()
                    or not final_category
                ):

                    st.warning(
                        "Fill all required details."
                    )

                elif price <= 0:

                    st.warning(
                        "Selling price must be positive."
                    )

                else:

                    try:

                        image_name = save_image(image)

                        add_product(
                            name.strip(),
                            brand.strip(),
                            final_category,
                            round(purchase_price, 2),
                            round(price, 2),
                            int(stock),
                            emoji,
                            image_name
                        )

                    except (
                        sqlite3.Error,
                        OSError,
                        ValueError
                    ) as error:

                        st.error(str(error))

                    else:

                        st.session_state.rn_message = (
                            "Product added successfully!"
                        )

                        st.rerun()

    # RESTOCK

    with tabs[2]:

        st.subheader("Restock Product")

        pid = st.selectbox(
            "Select Product",
            list(products.keys()),
            format_func=lambda x: products[x]["name"],
            key="restock_select"
        )

        if pid is not None:

            product = products[pid]

            a, b = st.columns(2)

            a.metric(
                "Current Stock",
                product["stock"]
            )

            b.metric(
                "Total Sold",
                product["sold"]
            )

            quantity = st.number_input(
                "Quantity to Add",
                min_value=1,
                max_value=100000,
                value=10,
                step=1
            )

            st.info(
                f"New Stock: "
                f"{product['stock'] + quantity}"
            )

            if st.button(
                "📥 Update Stock",
                type="primary"
            ):

                try:

                    restock_product(
                        pid, int(quantity)
                    )

                except (sqlite3.Error, ValueError) as error:

                    st.error(str(error))

                else:

                    st.session_state.rn_message = (
                        "Stock updated successfully!"
                    )

                    st.rerun()

    # EDIT PRODUCT

    with tabs[3]:

        st.subheader("Edit Product")

        pid = st.selectbox(
            "Select Product",
            list(products.keys()),
            format_func=lambda x: products[x]["name"],
            key="edit_select"
        )

        if pid is not None:

            product = products[pid]

            old_cost = product["purchase_price"]

            if pd.isna(old_cost):

                old_cost = 0.0

                st.warning(
                    "Enter the actual purchase price."
                )

            with st.form(f"edit_form_{pid}"):

                a, b = st.columns(2)

                with a:

                    name = st.text_input(
                        "Product Name",
                        value=product["name"]
                    )

                    brand = st.text_input(
                        "Brand",
                        value=product["brand"]
                    )

                    category = st.text_input(
                        "Category",
                        value=product["category"]
                    )

                with b:

                    purchase_price = st.number_input(
                        "Purchase Price (₹)",
                        min_value=0.0,
                        value=float(old_cost),
                        step=10.0
                    )

                    price = st.number_input(
                        "Selling Price (₹)",
                        min_value=0.0,
                        value=float(product["price"]),
                        step=10.0
                    )

                    image = st.file_uploader(
                        "Change Product Photo",
                        type=[
                            "jpg", "jpeg", "png", "webp"
                        ],
                        key=f"edit_image_{pid}"
                    )

                submitted = st.form_submit_button(
                    "💾 Save Changes",
                    type="primary"
                )

                if submitted:

                    if (
                        not name.strip()
                        or not brand.strip()
                        or not category.strip()
                        or price <= 0
                    ):

                        st.warning(
                            "Enter valid product details."
                        )

                    else:

                        try:

                            image_name = (

                                save_image(image)

                                if image is not None

                                else product["image"]
                            )

                            update_product(
                                pid,
                                name.strip(),
                                brand.strip(),
                                category.strip(),
                                round(purchase_price, 2),
                                round(price, 2),
                                image_name
                            )

                        except (
                            sqlite3.Error,
                            OSError,
                            ValueError
                        ) as error:

                            st.error(str(error))

                        else:

                            st.session_state.rn_message = (
                                "Product updated successfully!"
                            )

                            st.rerun()

    # BULK PURCHASE PRICE UPDATE

    with tabs[4]:

        st.subheader("Update All Purchase Prices")

        st.caption(
            "Enter actual purchase prices for existing products."
        )

        cost_df = product_df[[

            "id",
            "name",
            "brand",
            "price",
            "purchase_price"

        ]].copy()

        edited = st.data_editor(

            cost_df,

            hide_index=True,

            use_container_width=True,

            disabled=[
                "id", "name", "brand", "price"
            ],

            column_config={

                "id": "ID",

                "name": "Product",

                "brand": "Brand",

                "price":
                    st.column_config.NumberColumn(
                        "Selling Price",
                        format="₹%.2f"
                    ),

                "purchase_price":
                    st.column_config.NumberColumn(
                        "Purchase Price",
                        min_value=0.0,
                        format="₹%.2f"
                    )
            },

            key="bulk_cost_editor"
        )

        if st.button(
            "💾 Save Purchase Prices",
            type="primary"
        ):

            try:

                with connect_db() as conn:

                    for _, row in edited.iterrows():

                        value = row["purchase_price"]

                        if pd.notna(value):

                            conn.execute("""
                                UPDATE products
                                SET purchase_price = ?
                                WHERE id = ?
                            """, (
                                round(float(value), 2),
                                int(row["id"])
                            ))

                st.session_state.rn_message = (
                    "Purchase prices saved!"
                )

                st.rerun()

            except sqlite3.Error as error:

                st.error(str(error))

    # STOCK HISTORY

    with tabs[5]:

        st.subheader("Stock Movement History")

        history = get_stock_history()

        st.dataframe(
            history,
            hide_index=True,
            use_container_width=True
        )

        st.download_button(
            "📥 Download Stock History",
            history.to_csv(index=False),
            file_name="retailnex_stock_history.csv",
            mime="text/csv"
        )


# ==========================================
# PROFIT AND LOSS PAGE
# ==========================================

elif st.session_state.rn_page == "Profit & Loss":

    st.header("💰 Profit & Loss Analysis")

    finance = financial_summary()

    a, b, c = st.columns(3)

    with a:

        finance_card(
            "Total Sales Revenue",
            money(finance["revenue"]),
            "#818cf8"
        )

    with b:

        finance_card(
            "Total Purchase Cost of Sold Goods",
            money(finance["cost"]),
            "#fbbf24"
        )

    with c:

        finance_card(
            "Gross Profit / Loss",
            money(finance["net"]),
            "#4ade80"
            if finance["net"] >= 0
            else "#f87171"
        )

    a, b, c = st.columns(3)

    with a:

        finance_card(
            "Profitable Items",
            money(finance["profit"]),
            "#4ade80"
        )

    with b:

        finance_card(
            "Loss-making Items",
            money(finance["loss"]),
            "#f87171"
        )

    with c:

        finance_card(
            "Profit Margin",
            f"{finance['margin']:.2f}%",
            "#4ade80"
            if finance["margin"] >= 0
            else "#f87171"
        )

    if finance["unknown"]:

        st.warning(
            f"{finance['unknown']} older bills are "
            "excluded because purchase costs are unknown."
        )

    st.divider()

    report = get_profit_report()

    if report.empty:

        st.info(
            "Generate a bill to view profit and loss."
        )

    else:

        st.subheader("Product-wise Profit & Loss")

        report["Status"] = report["Profit / Loss"].apply(

            lambda x:

            "Profit" if x > 0

            else "Loss" if x < 0

            else "Break Even"
        )

        st.dataframe(
            report,
            hide_index=True,
            use_container_width=True
        )

        st.subheader("Profit & Loss Chart")

        chart = report.groupby(
            "Product"
        )["Profit / Loss"].sum().to_frame()

        chart["Profit"] = (
            chart["Profit / Loss"].clip(lower=0)
        )

        chart["Loss"] = (
            chart["Profit / Loss"].clip(upper=0)
        )

        st.bar_chart(
            chart[["Profit", "Loss"]],
            color=["#22c55e", "#ef4444"]
        )

        st.download_button(
            "📥 Download Profit & Loss Report",
            report.to_csv(index=False),
            file_name="retailnex_profit_loss.csv",
            mime="text/csv"
        )

    st.divider()

    st.subheader("Bill-wise Profit & Loss")

    bills = get_bills()

    st.dataframe(

        bills[[
            "Invoice",
            "Customer",
            "Date & Time",
            "Cost",
            "Total Amount",
            "Profit / Loss"
        ]],

        hide_index=True,

        use_container_width=True
    )

    st.caption(
        "Profit excludes GST and includes discounts. "
        "Rent, electricity, salaries and other "
        "operating expenses are not included."
    )


# ==========================================
# TRANSACTIONS PAGE
# ==========================================

elif st.session_state.rn_page == "Transactions":

    st.header("🧾 Transaction History")

    bills = get_bills()

    a, b, c = st.columns(3)

    a.metric(
        "Total Bills",
        len(bills)
    )

    b.metric(
        "Total Bill Amount",
        money(bills["Total Amount"].sum())
    )

    c.metric(
        "Average Bill",
        money(
            bills["Total Amount"].mean()
            if not bills.empty
            else 0
        )
    )

    search = st.text_input(
        "Search Customer or Invoice"
    )

    filtered = bills.copy()

    if search and not filtered.empty:

        filtered = filtered[

            filtered["Customer"].str.contains(
                search,
                case=False,
                regex=False
            )

            |

            filtered["Invoice"].str.contains(
                search,
                case=False,
                regex=False
            )
        ]

    st.dataframe(
        filtered,
        hide_index=True,
        use_container_width=True
    )

    st.download_button(
        "📥 Download Sales Report",
        filtered.to_csv(index=False),
        file_name="retailnex_sales.csv",
        mime="text/csv"
    )

    if not filtered.empty:

        st.divider()

        st.subheader("View Bill Details")

        invoice = st.selectbox(
            "Select Invoice",
            filtered["Invoice"].tolist()
        )

        items = get_bill_items(invoice)

        if items.empty:

            st.info(
                "Item details unavailable for this invoice."
            )

        else:

            st.dataframe(
                items,
                hide_index=True,
                use_container_width=True
            )


# ==========================================
# PRODUCTS PAGE
# ==========================================

elif st.session_state.rn_page == "Products":

    st.header("📋 Product Management")

    a, b, c = st.columns(3)

    a.metric(
        "Total Products",
        len(product_df)
    )

    b.metric(
        "Total Brands",
        product_df["brand"].nunique()
    )

    c.metric(
        "Total Categories",
        product_df["category"].nunique()
    )

    if role != "Staff":
        st.button("➕ Add or Edit Products", on_click=change_page, args=("Inventory",), type="primary")

    a, b, c = st.columns(3)

    with a:

        search = st.text_input(
            "Search Product"
        )

    with b:

        category = st.selectbox(
            "Category",
            ["All"] + categories,
            key="products_category"
        )

    with c:

        brand = st.selectbox(
            "Brand",
            ["All"] + brands,
            key="products_brand"
        )

    df = product_df.copy()

    if search:

        df = df[
            df["name"].str.contains(
                search,
                case=False,
                regex=False
            )
            |
            df["brand"].str.contains(
                search,
                case=False,
                regex=False
            )
        ]

    if category != "All":

        df = df[df["category"] == category]

    if brand != "All":

        df = df[df["brand"] == brand]

    df["unit_profit"] = (
        df["price"] - df["purchase_price"]
    )

    df = df[[

        "name",
        "brand",
        "category",
        "purchase_price",
        "price",
        "stock",
        "sold",
        "unit_profit"
    ]]

    df.columns = [

        "Product",
        "Brand",
        "Category",
        "Purchase Price",
        "Selling Price",
        "Available Stock",
        "Sold Quantity",
        "Unit Profit Before Discount"
    ]

    if role == "Staff":
        df = df.drop(columns=["Purchase Price", "Unit Profit Before Discount"])
    st.dataframe(
        df,
        hide_index=True,
        use_container_width=True
    )

    st.download_button(
        "📥 Download Product List",
        df.to_csv(index=False),
        file_name="retailnex_products.csv",
        mime="text/csv"
    )


# ==========================================
 # FOOTER
# ==========================================

if st.session_state.rn_page == "Employees" and role == "Admin":
    employees(BASE_DIR)

st.divider()

html("""
    <div style="text-align:center;
                color:#818cf8;
                font-size:13px;
                padding:15px;">

        RETAILNEX © 2026 |
        Smart Billing, Inventory & Profit Management |
        Python Internship Project

    </div>
""")
