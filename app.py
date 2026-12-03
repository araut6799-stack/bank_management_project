import json
import os
import random
import string

import streamlit as st

DB_FILE = "data.json"

st.set_page_config(page_title="MyBank", page_icon="🏦", layout="centered")


# ---------------------------------------------------------------
#  BACKEND  (your original logic)
# ---------------------------------------------------------------
def load_data():
    """Read data.json fresh on every run (Streamlit re-runs the script on each click)."""
    if not os.path.exists(DB_FILE):
        return []
    try:
        with open(DB_FILE, "r") as fs:
            return json.loads(fs.read())
    except Exception as err:
        st.warning(f"Could not read {DB_FILE} ({err}). Starting with an empty database.")
        return []


def save_data(data):
    with open(DB_FILE, "w") as fs:
        fs.write(json.dumps(data))


def generate_accountno():
    digits = random.choices(string.digits, k=3)
    alpha = random.choices(string.ascii_letters, k=2)
    special = random.choices("!@#$%^&*()", k=2)
    acc = digits + alpha + special
    random.shuffle(acc)
    return "".join(acc)


def find_user(data, account_no, pin):
    """Return the matching account dict, or None."""
    for acc in data:
        if acc["accountNo."] == account_no and acc["pin"] == pin:
            return acc
    return None


def login_fields(key):
    """Account number + PIN inputs. Returns (account_no, pin_text)."""
    c1, c2 = st.columns(2)
    acc_no = c1.text_input("Account Number", key=f"{key}_acc").strip()
    pin = c2.text_input("4-digit PIN", type="password", key=f"{key}_pin").strip()
    return acc_no, pin


def authenticate(data, acc_no, pin):
    if not acc_no or not pin.isdigit():
        st.error("Enter a valid account number and numeric PIN.")
        return None
    user = find_user(data, acc_no, int(pin))
    if user is None:
        st.error("No such user exists.")
    return user


# ---------------------------------------------------------------
#  PAGES
# ---------------------------------------------------------------
def page_home(data):
    st.title("🏦 MyBank")
    st.write("Welcome! Use the menu on the left to manage your bank account.")
    c1, c2 = st.columns(2)
    c1.metric("Total accounts", len(data))
    c2.metric("Total money in bank", f"₹ {sum(a['balance'] for a in data):,}")


def page_create(data):
    st.header("Create Account")
    with st.form("create_form", clear_on_submit=False):
        name = st.text_input("Name")
        c1, c2 = st.columns(2)
        age = c1.number_input("Age", min_value=0, max_value=120, step=1, value=18)
        contact = c2.text_input("Contact number")
        email = st.text_input("Email ID")
        pin = st.text_input("Choose a 4-digit PIN", type="password", max_chars=4)
        submitted = st.form_submit_button("Create Account", type="primary")

    if not submitted:
        return
    if not name.strip() or not email.strip():
        st.error("Name and email are required.")
    elif age < 18:
        st.error("You must be 18 or older to open an account.")
    elif not contact.strip().isdigit():
        st.error("Contact must contain digits only.")
    elif not (pin.isdigit() and 1000 <= int(pin) <= 9999):
        st.error("PIN must be exactly 4 digits (1000-9999).")
    else:
        info = {
            "name": name.strip(),
            "age": int(age),
            "contact": int(contact),
            "email": email.strip(),
            "pin": int(pin),
            "accountNo.": generate_accountno(),
            "balance": 0,
        }
        data.append(info)
        save_data(data)
        st.success("Bank Account Created Successfully!")
        st.info(f"Your account number is:  `{info['accountNo.']}`  — please save it.")
        st.json({k: v for k, v in info.items() if k != "pin"})


def page_deposit(data):
    st.header("Deposit Money")
    with st.form("deposit_form"):
        acc_no, pin = login_fields("dep")
        amount = st.number_input("Amount to deposit", min_value=0, step=100)
        submitted = st.form_submit_button("Deposit", type="primary")

    if submitted:
        user = authenticate(data, acc_no, pin)
        if user:
            if amount <= 0:
                st.error("Enter an amount greater than 0.")
            elif amount > 10000:
                st.error("Sorry, too big amount (max 10000 per deposit).")
            else:
                user["balance"] += int(amount)
                save_data(data)
                st.success("Money deposited successfully...")
                st.metric("New balance", f"₹ {user['balance']:,}")


def page_withdraw(data):
    st.header("Withdraw Money")
    with st.form("withdraw_form"):
        acc_no, pin = login_fields("wd")
        amount = st.number_input("Amount to withdraw", min_value=0, step=100)
        submitted = st.form_submit_button("Withdraw", type="primary")

    if submitted:
        user = authenticate(data, acc_no, pin)
        if user:
            if amount <= 0:
                st.error("Enter an amount greater than 0.")
            elif user["balance"] < amount:
                st.error("Insufficient funds...")
            else:
                user["balance"] -= int(amount)
                save_data(data)
                st.success("Money withdrawn successfully...")
                st.metric("New balance", f"₹ {user['balance']:,}")


def page_details(data):
    st.header("Account Details")
    with st.form("details_form"):
        acc_no, pin = login_fields("det")
        submitted = st.form_submit_button("Show Details", type="primary")

    if submitted:
        user = authenticate(data, acc_no, pin)
        if user:
            st.metric("Balance", f"₹ {user['balance']:,}")
            for k, v in user.items():
                if k not in ("pin", "balance"):
                    st.markdown(f"**{k}:** {v}")


def page_update(data):
    st.header("Update Details")
    st.caption("Leave a field empty if you don't want to change it. "
               "Account number and balance cannot be changed.")
    with st.form("update_form"):
        acc_no, pin = login_fields("upd")
        st.divider()
        c1, c2 = st.columns(2)
        new_name = c1.text_input("New name")
        new_email = c2.text_input("New email")
        new_age = c1.text_input("New age")
        new_contact = c2.text_input("New contact")
        new_pin = st.text_input("New PIN", type="password", max_chars=4)
        submitted = st.form_submit_button("Update", type="primary")

    if not submitted:
        return
    user = authenticate(data, acc_no, pin)
    if not user:
        return

    for label, val in (("Age", new_age), ("Contact", new_contact), ("PIN", new_pin)):
        if val.strip() and not val.strip().isdigit():
            return st.error(f"{label} must be a number.")
    if new_pin.strip() and not (1000 <= int(new_pin) <= 9999):
        return st.error("PIN must be exactly 4 digits.")
    if new_age.strip() and int(new_age) < 18:
        return st.error("Age must be 18 or above.")

    if new_name.strip():
        user["name"] = new_name.strip()
    if new_email.strip():
        user["email"] = new_email.strip()
    if new_age.strip():
        user["age"] = int(new_age)
    if new_contact.strip():
        user["contact"] = int(new_contact)
    if new_pin.strip():
        user["pin"] = int(new_pin)

    save_data(data)
    st.success("Details updated successfully...")


def page_delete(data):
    st.header("Delete Account")
    st.warning("This action cannot be undone.")
    with st.form("delete_form"):
        acc_no, pin = login_fields("del")
        confirm = st.checkbox("Yes, I really want to delete my account")
        submitted = st.form_submit_button("Delete Account", type="primary")

    if submitted:
        user = authenticate(data, acc_no, pin)
        if user:
            if not confirm:
                st.info("Bypassed — tick the confirmation box to delete.")
            else:
                data.remove(user)
                save_data(data)
                st.success("User deleted successfully.")


# ---------------------------------------------------------------
#  MAIN
# ---------------------------------------------------------------
PAGES = {
    "🏠 Home": page_home,
    "➕ Create Account": page_create,
    "💰 Deposit Money": page_deposit,
    "💸 Withdraw Money": page_withdraw,
    "📋 Show Details": page_details,
    "✏️ Update Details": page_update,
    "🗑️ Delete Account": page_delete,
}

st.sidebar.title("🏦 MyBank")
choice = st.sidebar.radio("Menu", list(PAGES.keys()), label_visibility="collapsed")

PAGES[choice](load_data())