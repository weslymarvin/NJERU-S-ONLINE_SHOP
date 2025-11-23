import sqlite3
import getpass
import os

COMPANY_NUMBER = "0112657330"
DB_FILE = "shop.db"

def initialize_db():
    """Create all tables if they do not exist."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    # USERS TABLE
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        passcode TEXT
    )
    """)

    # PRODUCTS TABLE
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE,
        price REAL,
        quantity INTEGER
    )
    """)

    # CART TABLE
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS cart (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        product_name TEXT,
        quantity INTEGER
    )
    """)

    conn.commit()
    conn.close()


class MpesaPayment:
    def simulate_mpesa(self, phone_number, amount):
        print("\nSimulating Mpesa:")
        print(f"Customer Number: {phone_number}")
        print(f"Till: {COMPANY_NUMBER}")
        print(f"Amount: KES {amount}\n")

    def process_payment(self, amount, phone_number):
        print("\nConfirming Mpesa payment...")
        mpesa_pin = getpass.getpass("ENTER YOUR PIN: ")
        if len(mpesa_pin) != 4 or not mpesa_pin.isdigit():
            print("INVALID PIN!")
            return False

        print(f"Payment of KES {amount} to {COMPANY_NUMBER} successful.")
        return True


class OnlineShoppingSystem:
    def __init__(self):
        self.conn = sqlite3.connect(DB_FILE)
        self.cursor = self.conn.cursor()
        self.current_user = None
        self.mpesa_payment = MpesaPayment()

    # REGISTRATION
    def register(self):
        print("\n--- REGISTER ---")
        username = input("Enter Username: ")
        passcode = getpass.getpass("Enter 4-digit Passcode: ")

        if len(passcode) != 4 or not passcode.isdigit():
            print("Passcode must be 4 digits!")
            return

        try:
            self.cursor.execute(
                "INSERT INTO users (username, passcode) VALUES (?, ?)",
                (username, passcode)
            )
            self.conn.commit()
            print("REGISTRATION SUCCESSFUL!")
        except sqlite3.IntegrityError:
            print("Username already exists!")

    # LOGIN
    def login(self):
        print("\n--- LOGIN ---")
        username = input("Username: ")
        passcode = getpass.getpass("Passcode: ")

        self.cursor.execute(
            "SELECT * FROM users WHERE username=? AND passcode=?",
            (username, passcode)
        )
        user = self.cursor.fetchone()

        if user:
            self.current_user = username
            print(f"Welcome {username}!")
            return True
        else:
            print("Invalid username or passcode!")
            return False

    # ADD TO CART
    def add_to_cart(self):
        print("\n--- ADD TO CART ---")
        product_name = input("Product Name: ")

        try:
            quantity = int(input("Quantity: "))
        except ValueError:
            print("Quantity must be a number!")
            return

        self.cursor.execute(
            "SELECT name, price, quantity FROM products WHERE name=?",
            (product_name,)
        )
        product = self.cursor.fetchone()

        if not product:
            print("Product not found!")
            return

        if product[2] < quantity:
            print("Not enough stock!")
            return

        self.cursor.execute(
            "INSERT INTO cart (username, product_name, quantity) VALUES (?, ?, ?)",
            (self.current_user, product_name, quantity)
        )
        self.conn.commit()
        print(f"Added {quantity} x {product_name} to cart.")

    # VIEW CART
    def view_cart(self):
        print("\n--- YOUR CART ---")
        self.cursor.execute(
            "SELECT product_name, quantity FROM cart WHERE username=?",
            (self.current_user,)
        )
        items = self.cursor.fetchall()

        if not items:
            print("Cart is empty.")
            return False

        total = 0
        detailed_items = []

        for name, qty in items:
            self.cursor.execute("SELECT price FROM products WHERE name=?", (name,))
            price = self.cursor.fetchone()[0]
            print(f"{name} - {qty} pcs - KES {price * qty}")
            total += price * qty
            detailed_items.append((name, qty))

        print(f"\nTOTAL: KES {total}")
        return detailed_items, total

    # CHECKOUT
    def checkout(self):
        cart_info = self.view_cart()
        if not cart_info:
            return

        cart_items, total_price = cart_info
        phone = input("Enter your Mpesa number: ")

        self.mpesa_payment.simulate_mpesa(phone, total_price)
        if not self.mpesa_payment.process_payment(total_price, phone):
            print("Payment failed.")
            return

        # Deduct stock
        for name, qty in cart_items:
            self.cursor.execute(
                "UPDATE products SET quantity = quantity - ? WHERE name=?",
                (qty, name)
            )

        # Clear cart
        self.cursor.execute(
            "DELETE FROM cart WHERE username=?",
            (self.current_user,)
        )
        self.conn.commit()

        print("Payment successful! Thank you for shopping.")

    # USER MENU
    def user_menu(self):
        while True:
            print("\n--- USER MENU ---")
            print("1. Add to cart")
            print("2. View cart")
            print("3. Checkout")
            print("4. Logout")

            choice = input("Choose: ")

            if choice == "1":
                self.add_to_cart()
            elif choice == "2":
                self.view_cart()
            elif choice == "3":
                self.checkout()
            elif choice == "4":
                print("Logged out!")
                return
            else:
                print("Invalid choice!")

    # MAIN MENU
    def start(self):
        while True:
            print("\n--- MAIN MENU ---")
            print("1. Register")
            print("2. Login")
            print("3. Exit")

            choice = input("Choose: ")

            if choice == "1":
                self.register()
            elif choice == "2":
                if self.login():
                    self.user_menu()
            elif choice == "3":
                print("Goodbye!")
                return
            else:
                print("Invalid choice!")


# START PROGRAM
if __name__ == "__main__":
    initialize_db()

    # Preload products
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    products = [
        ("iPhone 14", 95000, 10),
        ("Samsung A14", 21000, 20),
        ("Airpods Pro", 28000, 15)
    ]

    for p in products:
        cursor.execute(
            "INSERT OR IGNORE INTO products (name, price, quantity) VALUES (?, ?, ?)",
            p
        )

    conn.commit()
    conn.close()

    app = OnlineShoppingSystem()
    app.start()