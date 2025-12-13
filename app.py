import streamlit as st
import requests
from datetime import datetime

# ===============================
# BASIC CONFIG
# ===============================
st.set_page_config(page_title="Chocolate Info App", layout="centered")

# ===============================
# FIREBASE CONFIG (USE YOUR OWN)
# ===============================
FIREBASE_PROJECT_ID = "choko-mooko"
FIREBASE_WEB_API_KEY = "AIzaSyBHM8RjL5oP63iBihYMYKxzuTLuC1UUupA"

FIRESTORE_URL = (
    f"https://firestore.googleapis.com/v1/projects/"
    f"{FIREBASE_PROJECT_ID}/databases/(default)/documents"
)

# ===============================
# FREE CHOCOLATE DATABASE
# ===============================
CHOCOLATE_DB = {
    "dairy milk": {
        "country": "United Kingdom",
        "history": "Cadbury Dairy Milk was introduced in 1905.",
        "ingredients": "Milk solids, cocoa, sugar",
        "recipe": "Melt milk chocolate, add cocoa powder, mix and chill for 5 minutes."
    },
    "kitkat": {
        "country": "United Kingdom",
        "history": "KitKat was launched in 1935 as a wafer chocolate.",
        "ingredients": "Wafer, cocoa, sugar, milk solids",
        "recipe": "Layer wafers, dip in melted chocolate and chill."
    },
    "ferrero rocher": {
        "country": "Italy",
        "history": "Ferrero Rocher was created in 1982 by Ferrero.",
        "ingredients": "Hazelnuts, cocoa, milk, sugar",
        "recipe": "Crush hazelnuts, mix with melted chocolate, shape and chill."
    }
}

# ===============================
# SIMPLE AUTH (EMAIL ONLY)
# ===============================
st.title("🍫 Chocolate Info App")

if "user_email" not in st.session_state:
    st.session_state.user_email = None

if not st.session_state.user_email:
    email = st.text_input("Enter your email to continue")
    if st.button("Login"):
        if "@" in email:
            st.session_state.user_email = email
            st.experimental_rerun()
        else:
            st.error("Enter a valid email")
    st.stop()

# ===============================
# MAIN APP
# ===============================
st.success(f"Logged in as {st.session_state.user_email}")

choco = st.text_input("Enter chocolate name").lower().strip()

if st.button("Search Chocolate"):
    if choco in CHOCOLATE_DB:
        data = CHOCOLATE_DB[choco]

        st.subheader(f"🌍 Origin: {data['country']}")
        st.write("📜 **History**")
        st.write(data["history"])

        st.write("🧾 **Ingredients**")
        st.write(data["ingredients"])

        st.write("👩‍🍳 **5-Minute Recipe**")
        st.write(data["recipe"])

        # SAVE SEARCH TO FIRESTORE
        doc = {
            "fields": {
                "user_email": {"stringValue": st.session_state.user_email},
                "chocolate_name": {"stringValue": choco},
                "searched_at": {"stringValue": datetime.utcnow().isoformat()}
            }
        }

        requests.post(
            f"{FIRESTORE_URL}/chocolate_searches",
            json=doc
        )

    else:
        st.warning("Chocolate not found. Try Dairy Milk, KitKat, Ferrero Rocher.")

# ===============================
# USER SEARCH HISTORY
# ===============================
st.divider()
st.subheader("📜 My Searches")

resp = requests.get(
    f"{FIRESTORE_URL}/chocolate_searches"
)

if resp.status_code == 200:
    docs = resp.json().get("documents", [])
    for d in docs[::-1]:
        fields = d["fields"]
        if fields["user_email"]["stringValue"] == st.session_state.user_email:
            st.write("🍫", fields["chocolate_name"]["stringValue"])
