import streamlit as st
import pandas as pd
from datetime import datetime
import os
import json

# ==========================================
# 1. DESIGN & STYLING (Extrem-Modus für Buttons)
# ==========================================
st.set_page_config(page_title="Mamas Haushalts-Helfer", page_icon="🏠")

st.markdown("""
    <style>
    /* Hintergrund & Sidebar */
    .stApp { background-color: #fdf5e6; }
    [data-testid="stSidebar"] { background-color: #f5deb3; }
    
    /* Texte: Schwarz, Groß und gut lesbar */
    .stMarkdown, p, span, label, .stSelectbox label { 
        color: #000000 !important; 
        font-size: 19px !important; 
        font-weight: 500 !important;
    }
    h1 { color: #8b4513 !important; text-align: center; border-bottom: 2px solid #d2691e; padding-bottom: 10px; }
    h2, h3 { color: #5d4037 !important; }

    /* AUSWAHLBOXEN (Selectbox): Weißer Hintergrund, schwarze Schrift */
    div[data-baseweb="select"] > div { 
        background-color: #ffffff !important; 
        color: #000000 !important; 
        border: 2px solid #d2691e !important; 
    }
    div[data-testid="stSelectbox"] div div { color: #000000 !important; }

    /* =========================================================
       ALLE BUTTONS (Auch der Speichern-Knopf im Formular!)
       ========================================================= */
    button[kind="secondary"], button[kind="primary"], button[kind="primaryFormSubmit"] {
        background-color: #d2691e !important;
        color: #ffffff !important;
        font-weight: bold !important;
        font-size: 18px !important;
        border: 2px solid #8b4513 !important;
        border-radius: 12px !important;
    }
    
    /* Zwingt auch den Text IM Button dazu, weiß zu sein */
    button[kind="secondary"] *, button[kind="primary"] *, button[kind="primaryFormSubmit"] * {
        color: #ffffff !important;
    }

    /* INFO-BOXEN (Weißer Hintergrund für Kontrast) */
    .stAlert { 
        background-color: #ffffff !important; 
        color: #000000 !important; 
        border: 2px solid #d2691e !important; 
    }
    .stAlert div { color: #000000 !important; }

    /* Trennlinien */
    hr { border: 1px solid #d2691e; }
    </style>
    """, unsafe_allow_html=True)

# ==========================================
# 2. HILFSFUNKTIONEN (DATEI-MANAGEMENT)
# ==========================================

def load_kuehlschrank():
    if os.path.exists("kuehlschrank_daten.csv"):
        return pd.read_csv("kuehlschrank_daten.csv")
    return pd.DataFrame(columns=["Produkt", "Menge", "Ablaufdatum"])

def save_kuehlschrank(df):
    df.to_csv("kuehlschrank_daten.csv", index=False)

def load_recipes():
    if os.path.exists("rezepte.json"):
        with open("rezepte.json", "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def save_recipes(recipes):
    with open("rezepte.json", "w", encoding="utf-8") as f:
        json.dump(recipes, f, indent=4, ensure_ascii=False)

# ==========================================
# 3. NAVIGATION & APP-TITEL
# ==========================================
st.title("Mamas Haushalts-Manager 🏠")
menu = st.sidebar.selectbox("Wohin möchtest du?", ["Kühlschrank", "Einkaufsliste", "Rezepte", "Brot-Tracker"])

# ==========================================
# 4. MODULE
# ==========================================

# --- KÜHLSCHRANK ---
if menu == "Kühlschrank":
    st.header("❄️ Kühlschrankverwaltung")
    df = load_kuehlschrank()

    # Ablauf-Warnungen
    if not df.empty:
        df['Ablaufdatum'] = pd.to_datetime(df['Ablaufdatum']).dt.date
        heute = datetime.now().date()
        for _, row in df.iterrows():
            tage = (row['Ablaufdatum'] - heute).days
            if tage < 0: st.error(f"❌ {row['Produkt']} ist abgelaufen!")
            elif tage <= 2: st.warning(f"🔔 {row['Produkt']} läuft bald ab!")

    # Neues Lebensmittel
    with st.expander("➕ Neues Lebensmittel hinzufügen"):
        with st.form("add_form"):
            p = st.text_input("Was packst du in den Kühlschrank?")
            m = st.number_input("Anzahl", min_value=1, value=1)
            d = st.date_input("Ablaufdatum")
            # Dieser Button ist jetzt definitiv orange!
            if st.form_submit_button("Speichern"):
                if p:
                    new_df = pd.DataFrame([[p, m, d]], columns=df.columns)
                    df = pd.concat([df, new_df], ignore_index=True)
                    save_kuehlschrank(df)
                    st.rerun()

    st.subheader("Aktueller Inhalt")
    if not df.empty:
        for i, row in df.iterrows():
            c1, c2, c3, c4 = st.columns([3, 2, 2, 1])
            c1.write(f"**{row['Produkt']}**")
            c2.write(f"📅 {row['Ablaufdatum']}")
            
            # HIER IST DIE NEUE MENGEN-FUNKTION:
            # Ein Zahlenfeld direkt in der Zeile. Ändert man die Zahl, speichert es sofort!
            aktuelle_menge = int(row['Menge'])
            neue_menge = c3.number_input("Menge", min_value=0, value=aktuelle_menge, key=f"menge_{i}", label_visibility="collapsed")
            
            # Wenn Mama die Zahl ändert:
            if neue_menge != aktuelle_menge:
                if neue_menge == 0:
                    df = df.drop(i) # Bei 0 wird das Produkt gelöscht
                else:
                    df.at[i, 'Menge'] = neue_menge
                save_kuehlschrank(df)
                st.rerun()
                
            # Mülleimer-Knopf zum sofortigen Löschen
            if c4.button("🗑️", key=f"del_{i}"):
                df = df.drop(i)
                save_kuehlschrank(df)
                st.rerun()
            st.divider()
    else:
        st.info("Der Kühlschrank ist leer.")

# --- EINKAUFSLISTE ---
elif menu == "Einkaufsliste":
    st.header("🛒 Einkaufsliste")
    if os.path.exists("einkaufsliste.txt"):
        with open("einkaufsliste.txt", "r", encoding="utf-8") as f:
            list_items = f.read().splitlines()
    else: list_items = []

    neu = st.text_input("Was fehlt?")
    if st.button("Auf die Liste"):
        if neu:
            with open("einkaufsliste.txt", "a", encoding="utf-8") as f: f.write(neu + "\n")
            st.rerun()

    for i, item in enumerate(list_items):
        c1, c2 = st.columns([4, 1])
        c1.write(f"✅ {item}")
        if c2.button("Erledigt", key=f"e_{i}"):
            list_items.pop(i)
            with open("einkaufsliste.txt", "w", encoding="utf-8") as f:
                for x in list_items: f.write(x + "\n")
            st.rerun()

# --- REZEPTE ---
elif menu == "Rezepte":
    st.header("📖 Rezeptsammlung")
    recipes = load_recipes()
    suche = st.text_input("🔍 Suchen...").lower()
    gefiltert = [r for r in recipes.keys() if suche in r.lower()]

    if recipes:
        wahl = st.selectbox("Wähle ein Rezept:", ["-- Bitte wählen --"] + gefiltert)
        if wahl != "-- Bitte wählen --":
            r_data = recipes[wahl]
            col1, col2 = st.columns(2)
            with col1:
                st.markdown("### 🛒 Zutaten")
                st.info(r_data["zutaten"])
                if st.button("➕ Alle Zutaten zum Einkauf"):
                    with open("einkaufsliste.txt", "a", encoding="utf-8") as f:
                        for z in r_data["zutaten"].splitlines():
                            if z.strip(): f.write(z.strip() + "\n")
                    st.success("Erledigt!")
            with col2:
                st.markdown("### 🍳 Anleitung")
                st.write(r_data["anleitung"])
            if st.button("🗑️ Rezept löschen"):
                del recipes[wahl]; save_recipes(recipes); st.rerun()
    
    with st.expander("➕ Neues Rezept speichern"):
        with st.form("rezept_form"):
            t = st.text_input("Name")
            z = st.text_area("Zutaten (pro Zeile eine)")
            a = st.text_area("Anleitung")
            if st.form_submit_button("Rezept Speichern"):
                if t: 
                    recipes[t] = {"zutaten": z, "anleitung": a}
                    save_recipes(recipes)
                    st.rerun()

# --- BROT-TRACKER ---
elif menu == "Brot-Tracker":
    st.header("🍞 Brot-Tracker")
    datum_file = "brot_datum.txt"
    letztes = open(datum_file, "r").read() if os.path.exists(datum_file) else "Noch nie"
    st.write(f"Zuletzt gebacken am: **{letztes}**")
    if st.button("Ich habe gerade gebacken!"):
        with open(datum_file, "w") as f: f.write(datetime.now().strftime("%d.%m.%Y, %H:%M"))
        st.rerun()