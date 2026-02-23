

import streamlit as st
import json
import random
import string
from pathlib import Path
from datetime import datetime

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Broadway Bank",
    page_icon="🏦",
    layout="centered"
)

# ---------------- DATABASE ----------------
DB_FILE = "data.json"

def load_data():
    if Path(DB_FILE).exists():
        with open(DB_FILE, "r") as f:
            return json.load(f)
    return []

def save_data(data):
    with open(DB_FILE, "w") as f:
        json.dump(data, f, indent=4)

data = load_data()

# ---------------- UTILITIES ----------------
def generate_account():
    return "".join(random.sample(string.ascii_uppercase + string.digits, 8))

def authenticate(account, pin):
    for user in data:
        if user["accountno"] == account and user["pin"] == pin:
            return user
    return None

def check_phone_unique(phone):
    for user in data:
        if user["phoneno"] == phone:
            return False
    return True

# ---------------- STYLES ----------------
st.markdown("""
<style>
body { background:#F3F4F6; font-family: 'Segoe UI', sans-serif; }
.box {
    background:#FFFFFF; 
    padding:28px; 
    border-radius:16px; 
    box-shadow:0 10px 30px rgba(0,0,0,0.12); 
    margin-bottom:25px;
    border-left:8px solid #FBBF24;
}
.title { text-align:center; font-size:36px; font-weight:900; color:#1E3A8A; letter-spacing:1px; }
.subtitle { text-align:center; color:#475569; font-style:italic; margin-bottom:20px; }
.section { font-size:22px; font-weight:700; color:#1E40AF; border-bottom:3px solid #FBBF24; margin-bottom:18px; padding-bottom:6px; }
.footer { text-align:center; color:#64748b; font-size:13px; margin-top:20px; }
.button-style {
    background:linear-gradient(90deg,#1E3A8A,#3B82F6);
    color:white; 
    font-weight:bold;
}
.gold { color:#FBBF24; font-weight:bold;}
.transaction-success { color:#10B981; font-weight:bold; }
.transaction-error { color:#EF4444; font-weight:bold; }
.balance-bar { height:24px; border-radius:12px; background:#E5E7EB; margin-bottom:10px; }
.balance-fill { height:24px; border-radius:12px; background:#FBBF24; text-align:center; color:white; font-weight:bold; line-height:24px; }
</style>
""", unsafe_allow_html=True)

# ---------------- HEADER ----------------
st.markdown("""
<div class="box">
<div class="title">🏦 Broadway Bank</div>
<div class="subtitle gold">Where Trust Meets Innovation ✨</div>
</div>
""", unsafe_allow_html=True)

# ---------------- SIDEBAR ----------------
menu = st.sidebar.radio(
    "🏛️ Banking Services",
    [
        "Login / Check User",
        "Create Account",
        "Deposit Money",
        "Withdraw Money",
        "Account Details",
        "Update Account",
        "Delete Account"
    ]
)

# ---------------- USER LOGIN CHECK ----------------
if menu == "Login / Check User":
    st.markdown('<div class="box">', unsafe_allow_html=True)
    st.markdown('<div class="section">🔎 Check User Status</div>', unsafe_allow_html=True)

    acc = st.text_input("Account Number")
    pin = st.text_input("PIN", type="password")
    if st.button("Check", key="check_btn"):
        user = authenticate(acc, int(pin)) if pin.isdigit() else None
        if user:
            st.success(f"Welcome back, {user['name']}! ✅ Existing user.")
            user["last_login"] = str(datetime.now())
            save_data(data)
        else:
            st.info("You are a new user. Please create an account.")
    st.markdown('</div>', unsafe_allow_html=True)

# ---------------- CREATE ACCOUNT ----------------
elif menu == "Create Account":
    st.markdown('<div class="box">', unsafe_allow_html=True)
    st.markdown('<div class="section">📝 Create New Account</div>', unsafe_allow_html=True)

    with st.form("create_form", clear_on_submit=True):
        name = st.text_input("Full Name")
        age = st.number_input("Age", 1, 100)
        phone = st.text_input("Phone Number")
        email = st.text_input("Email")
        pin = st.text_input("4-digit PIN", type="password")
        submit = st.form_submit_button("Create Account")

    if submit:
        if age < 18:
            st.error("❌ Minimum age is 18.")
        elif not phone.isdigit() or len(phone) != 10:
            st.error("❌ Phone number must be 10 digits.")
        elif not check_phone_unique(phone):
            st.error("❌ Phone number already exists.")
        elif not pin.isdigit() or len(pin) != 4:
            st.error("❌ PIN must be 4 digits.")
        else:
            acc = generate_account()
            data.append({
                "name": name,
                "age": age,
                "phoneno": phone,
                "email": email,
                "pin": int(pin),
                "accountno": acc,
                "balance": 0,
                "last_login": str(datetime.now()),
                "transactions": []
            })
            save_data(data)
            st.success("✅ Account created successfully!")
            st.info(f"Your Account Number: **{acc}** ✨")

    st.markdown('</div>', unsafe_allow_html=True)

# ---------------- DEPOSIT ----------------
elif menu == "Deposit Money":
    st.markdown('<div class="box">', unsafe_allow_html=True)
    st.markdown('<div class="section">💰 Deposit Money</div>', unsafe_allow_html=True)

    with st.form("deposit_form", clear_on_submit=True):
        acc = st.text_input("Account Number")
        pin = st.text_input("PIN", type="password")
        amount = st.number_input("Amount", 1, 10000)
        submit = st.form_submit_button("Deposit")

    if submit:
        user = authenticate(acc, int(pin)) if pin.isdigit() else None
        if not user:
            st.error("❌ Invalid account or PIN.")
        else:
            user["balance"] += amount
            user["transactions"].append({"type": "Deposit", "amount": amount, "time": str(datetime.now())})
            save_data(data)
            st.success(f"💵 ₹{amount} deposited successfully!")
            st.markdown(f"""
            <div class="balance-bar">
                <div class="balance-fill" style="width:{min(user['balance']/100,100)}%;">₹{user['balance']}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)

# ---------------- WITHDRAW ----------------
elif menu == "Withdraw Money":
    st.markdown('<div class="box">', unsafe_allow_html=True)
    st.markdown('<div class="section">🏧 Withdraw Money</div>', unsafe_allow_html=True)

    with st.form("withdraw_form", clear_on_submit=True):
        acc = st.text_input("Account Number")
        pin = st.text_input("PIN", type="password")
        amount = st.number_input("Amount", 1, 10000)
        submit = st.form_submit_button("Withdraw")

    if submit:
        user = authenticate(acc, int(pin)) if pin.isdigit() else None
        if not user:
            st.error("❌ Invalid account or PIN.")
        elif user["balance"] < amount:
            st.error("❌ Insufficient balance.")
        else:
            user["balance"] -= amount
            user["transactions"].append({"type": "Withdraw", "amount": amount, "time": str(datetime.now())})
            save_data(data)
            st.success(f"💸 ₹{amount} withdrawn successfully!")
            st.markdown(f"""
            <div class="balance-bar">
                <div class="balance-fill" style="width:{min(user['balance']/100,100)}%;">₹{user['balance']}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)

# ---------------- ACCOUNT DETAILS ----------------
elif menu == "Account Details":
    st.markdown('<div class="box">', unsafe_allow_html=True)
    st.markdown('<div class="section">📊 Account Details</div>', unsafe_allow_html=True)

    with st.form("details_form", clear_on_submit=True):
        acc = st.text_input("Account Number")
        pin = st.text_input("PIN", type="password")
        submit = st.form_submit_button("View Details")

    if submit:
        user = authenticate(acc, int(pin)) if pin.isdigit() else None
        if not user:
            st.error("❌ Invalid credentials.")
        else:
            st.success(f"Welcome, {user['name']} 🏦")
            st.write("Age:", user["age"])
            st.write("Phone:", user["phoneno"])
            st.write("Email:", user["email"])
            st.write("Account Number:", user["accountno"])
            st.markdown(f"**Balance:** ₹{user['balance']}")

            # Show last 5 transactions
            if user.get("transactions"):
                st.subheader("Recent Transactions 📜")
                for t in reversed(user["transactions"][-5:]):
                    color = "transaction-success" if t["type"]=="Deposit" else "transaction-error"
                    st.markdown(f"<span class='{color}'>{t['time']} | {t['type']} ₹{t['amount']}</span>", unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)

# ---------------- UPDATE ----------------
elif menu == "Update Account":
    st.markdown('<div class="box">', unsafe_allow_html=True)
    st.markdown('<div class="section">✏️ Update Account</div>', unsafe_allow_html=True)

    with st.form("update_form", clear_on_submit=True):
        acc = st.text_input("Account Number")
        pin = st.text_input("PIN", type="password")
        new_name = st.text_input("New Name")
        new_phone = st.text_input("New Phone")
        new_email = st.text_input("New Email")
        submit = st.form_submit_button("Update")

    if submit:
        user = authenticate(acc, int(pin)) if pin.isdigit() else None
        if not user:
            st.error("❌ Invalid credentials.")
        else:
            if new_name:
                user["name"] = new_name
            if new_phone:
                if check_phone_unique(new_phone) or new_phone==user["phoneno"]:
                    user["phoneno"] = new_phone
                else:
                    st.error("❌ Phone number already exists. Not updated.")
            if new_email:
                user["email"] = new_email
            save_data(data)
            st.success("✅ Account updated successfully.")

    st.markdown('</div>', unsafe_allow_html=True)

# ---------------- DELETE ----------------
elif menu == "Delete Account":
    st.markdown('<div class="box">', unsafe_allow_html=True)
    st.markdown('<div class="section">🗑️ Delete Account</div>', unsafe_allow_html=True)

    with st.form("delete_form", clear_on_submit=True):
        acc = st.text_input("Account Number")
        pin = st.text_input("PIN", type="password")
        submit = st.form_submit_button("Delete Account")

    if submit:
        user = authenticate(acc, int(pin)) if pin.isdigit() else None
        if not user:
            st.error("❌ Invalid credentials.")
        else:
            data.remove(user)
            save_data(data)
            st.success("✅ Account deleted successfully.")

    st.markdown('</div>', unsafe_allow_html=True)

# ---------------- FOOTER ----------------
st.markdown("<p class='footer'>© 2026 Broadway Bank - Premium Banking Experience</p>", unsafe_allow_html=True)