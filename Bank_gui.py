import json
import random
import string
import tkinter as tk
from tkinter import ttk, messagebox


# ---------------------------------------------------------------
#  BACKEND  (your original logic, cleaned up)
# ---------------------------------------------------------------
class Bank:
    database = "data.json"
    data = []

    try:
        with open(database, "r") as fs:
            data = json.loads(fs.read())
    except Exception as err:
        print(f"Could not load data ({err}). Starting with empty database.")
        data = []

    @classmethod
    def update(cls):
        with open(cls.database, "w") as fs:
            fs.write(json.dumps(cls.data))

    @staticmethod
    def generate_accountno():
        digits = random.choices(string.digits, k=3)
        alpha = random.choices(string.ascii_letters, k=2)
        special = random.choices("!@#$%^&*()", k=2)
        acc = digits + alpha + special
        random.shuffle(acc)
        return "".join(acc)

    @classmethod
    def find_user(cls, account_no, pin):
        """Return the matching account dict, or None."""
        for acc in cls.data:
            if acc["accountNo."] == account_no and acc["pin"] == pin:
                return acc
        return None


# ---------------------------------------------------------------
#  FRONTEND  (Tkinter)
# ---------------------------------------------------------------
class BankApp(tk.Tk):
    BG = "#f4f6fb"
    SIDEBAR = "#1f2a44"
    ACCENT = "#3b82f6"

    def __init__(self):
        super().__init__()
        self.title("Bank Management System")
        self.geometry("820x560")
        self.minsize(760, 520)
        self.configure(bg=self.BG)

        self._setup_styles()
        self._build_layout()
        self.show_home()

    # ---------- styling ----------
    def _setup_styles(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TLabel", background=self.BG, font=("Segoe UI", 11))
        style.configure("Title.TLabel", font=("Segoe UI", 18, "bold"),
                        foreground=self.SIDEBAR)
        style.configure("TEntry", padding=5)
        style.configure("Accent.TButton", background=self.ACCENT,
                        foreground="white", font=("Segoe UI", 11, "bold"),
                        padding=8)
        style.map("Accent.TButton", background=[("active", "#2563eb")])

    # ---------- layout ----------
    def _build_layout(self):
        sidebar = tk.Frame(self, bg=self.SIDEBAR, width=210)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        tk.Label(sidebar, text="🏦 MyBank", bg=self.SIDEBAR, fg="white",
                 font=("Segoe UI", 18, "bold")).pack(pady=(25, 20))

        menu = [
            ("Create Account", self.show_create),
            ("Deposit Money", self.show_deposit),
            ("Withdraw Money", self.show_withdraw),
            ("Show Details", self.show_details),
            ("Update Details", self.show_update),
            ("Delete Account", self.show_delete),
            ("Exit", self.destroy),
        ]
        for text, cmd in menu:
            btn = tk.Button(sidebar, text=text, command=cmd, bg=self.SIDEBAR,
                            fg="white", activebackground=self.ACCENT,
                            activeforeground="white", relief="flat",
                            font=("Segoe UI", 11), anchor="w", padx=20,
                            pady=8, cursor="hand2", bd=0)
            btn.pack(fill="x", pady=1)

        self.content = tk.Frame(self, bg=self.BG)
        self.content.pack(side="right", fill="both", expand=True, padx=30, pady=25)

    def _clear(self, title):
        for w in self.content.winfo_children():
            w.destroy()
        ttk.Label(self.content, text=title, style="Title.TLabel").pack(
            anchor="w", pady=(0, 20))

    def _form(self, fields, button_text, command):
        """fields: list of (label, key, is_secret). Returns dict of Entry widgets."""
        form = tk.Frame(self.content, bg=self.BG)
        form.pack(anchor="w")
        entries = {}
        for row, (label, key, secret) in enumerate(fields):
            ttk.Label(form, text=label).grid(row=row, column=0, sticky="w",
                                              pady=6, padx=(0, 15))
            e = ttk.Entry(form, width=32, show="*" if secret else "")
            e.grid(row=row, column=1, pady=6)
            entries[key] = e
        ttk.Button(self.content, text=button_text, style="Accent.TButton",
                   command=lambda: command(entries)).pack(anchor="w", pady=20)
        return entries

    @staticmethod
    def _get(entries, key):
        return entries[key].get().strip()

    def _login(self, entries):
        """Validate account no + pin fields. Returns account dict or None."""
        acc_no = self._get(entries, "acc")
        pin = self._get(entries, "pin")
        if not acc_no or not pin.isdigit():
            messagebox.showerror("Error", "Enter a valid account number and numeric PIN.")
            return None
        user = Bank.find_user(acc_no, int(pin))
        if user is None:
            messagebox.showerror("Error", "No such user exists.")
        return user

    # ---------- screens ----------
    def show_home(self):
        self._clear("Welcome")
        ttk.Label(self.content,
                  text="Choose an option from the menu on the left\nto get started.",
                  font=("Segoe UI", 13)).pack(anchor="w")

    # --- 1. create ---
    def show_create(self):
        self._clear("Create Account")
        self._form([
            ("Name", "name", False),
            ("Age", "age", False),
            ("Contact", "contact", False),
            ("Email ID", "email", False),
            ("4-digit PIN", "pin", True),
        ], "Create Account", self.create_account)

    def create_account(self, e):
        name, email = self._get(e, "name"), self._get(e, "email")
        age, contact, pin = self._get(e, "age"), self._get(e, "contact"), self._get(e, "pin")

        if not name or not email:
            return messagebox.showerror("Error", "Name and email are required.")
        if not (age.isdigit() and contact.isdigit() and pin.isdigit()):
            return messagebox.showerror("Error", "Age, contact and PIN must be numbers.")
        if int(age) < 18:
            return messagebox.showerror("Error", "You must be 18 or older.")
        if not (1000 <= int(pin) <= 9999):
            return messagebox.showerror("Error", "PIN must be exactly 4 digits (1000-9999).")

        info = {
            "name": name,
            "age": int(age),
            "contact": int(contact),
            "email": email,
            "pin": int(pin),
            "accountNo.": Bank.generate_accountno(),
            "balance": 0,
        }
        Bank.data.append(info)
        Bank.update()

        details = "\n".join(f"{k} : {v}" for k, v in info.items())
        messagebox.showinfo("Account Created", f"Bank Account Created Successfully!\n\n{details}")
        self.show_home()

    # --- 2. deposit ---
    def show_deposit(self):
        self._clear("Deposit Money")
        self._form([
            ("Account Number", "acc", False),
            ("PIN", "pin", True),
            ("Amount", "amount", False),
        ], "Deposit", self.deposit)

    def deposit(self, e):
        user = self._login(e)
        if not user:
            return
        amt = self._get(e, "amount")
        if not amt.isdigit() or int(amt) <= 0:
            return messagebox.showerror("Error", "Enter a valid positive amount.")
        if int(amt) > 10000:
            return messagebox.showerror("Error", "Sorry, too big amount (max 10000 per deposit).")
        user["balance"] += int(amt)
        Bank.update()
        messagebox.showinfo("Success",
                            f"Money deposited successfully.\nNew balance: {user['balance']}")
        self.show_home()

    # --- 3. withdraw ---
    def show_withdraw(self):
        self._clear("Withdraw Money")
        self._form([
            ("Account Number", "acc", False),
            ("PIN", "pin", True),
            ("Amount", "amount", False),
        ], "Withdraw", self.withdraw)

    def withdraw(self, e):
        user = self._login(e)
        if not user:
            return
        amt = self._get(e, "amount")
        if not amt.isdigit() or int(amt) <= 0:
            return messagebox.showerror("Error", "Enter a valid positive amount.")
        if user["balance"] < int(amt):
            return messagebox.showerror("Error", "Insufficient funds.")
        user["balance"] -= int(amt)
        Bank.update()
        messagebox.showinfo("Success",
                            f"Money withdrawn successfully.\nNew balance: {user['balance']}")
        self.show_home()

    # --- 4. show details ---
    def show_details(self):
        self._clear("Account Details")
        self._form([
            ("Account Number", "acc", False),
            ("PIN", "pin", True),
        ], "Show Details", self.display_details)
        self.details_box = tk.Label(self.content, bg=self.BG, justify="left",
                                    font=("Consolas", 11), anchor="w")
        self.details_box.pack(anchor="w")

    def display_details(self, e):
        user = self._login(e)
        if not user:
            return
        text = "\n".join(f"{k:<12} -> {v}" for k, v in user.items() if k != "pin")
        self.details_box.config(text=text)

    # --- 5. update ---
    def show_update(self):
        self._clear("Update Details")
        ttk.Label(self.content,
                  text="Leave a field empty if you don't want to change it.\n"
                       "Account number and balance cannot be changed.").pack(anchor="w", pady=(0, 10))
        self._form([
            ("Account Number", "acc", False),
            ("Current PIN", "pin", True),
            ("New Name", "name", False),
            ("New PIN", "new_pin", True),
            ("New Age", "age", False),
            ("New Email", "email", False),
            ("New Contact", "contact", False),
        ], "Update", self.update_details)

    def update_details(self, e):
        user = self._login(e)
        if not user:
            return

        new_name, new_email = self._get(e, "name"), self._get(e, "email")
        new_pin, new_age, new_contact = (self._get(e, "new_pin"),
                                         self._get(e, "age"),
                                         self._get(e, "contact"))

        for label, val in (("PIN", new_pin), ("Age", new_age), ("Contact", new_contact)):
            if val and not val.isdigit():
                return messagebox.showerror("Error", f"{label} must be a number.")
        if new_pin and not (1000 <= int(new_pin) <= 9999):
            return messagebox.showerror("Error", "PIN must be exactly 4 digits.")
        if new_age and int(new_age) < 18:
            return messagebox.showerror("Error", "Age must be 18 or above.")

        if new_name:
            user["name"] = new_name
        if new_email:
            user["email"] = new_email
        if new_pin:
            user["pin"] = int(new_pin)
        if new_age:
            user["age"] = int(new_age)
        if new_contact:
            user["contact"] = int(new_contact)

        Bank.update()
        messagebox.showinfo("Success", "Details updated successfully.")
        self.show_home()

    # --- 6. delete ---
    def show_delete(self):
        self._clear("Delete Account")
        self._form([
            ("Account Number", "acc", False),
            ("PIN", "pin", True),
        ], "Delete Account", self.delete_user)

    def delete_user(self, e):
        user = self._login(e)
        if not user:
            return
        if messagebox.askyesno("Confirm", "Do you really want to delete your account?"):
            Bank.data.remove(user)
            Bank.update()
            messagebox.showinfo("Deleted", "User deleted successfully.")
            self.show_home()


if __name__ == "__main__":
    BankApp().mainloop()
