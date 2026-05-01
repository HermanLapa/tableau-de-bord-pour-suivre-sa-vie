import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, date
import json
import os
import bcrypt
from streamlit_option_menu import option_menu

# Configuration
st.set_page_config(
    page_title="Ma Vie - Tableau de Bord Personnel",
    page_icon="🌟",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==================== GESTION DES UTILISATEURS ====================

def hash_password(password):
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

def check_password(password, hashed):
    return bcrypt.checkpw(password.encode(), hashed.encode())

def load_users():
    if os.path.exists('data/users.json'):
        with open('data/users.json', 'r') as f:
            return json.load(f)
    return {}

def save_users(users):
    with open('data/users.json', 'w') as f:
        json.dump(users, f, indent=4)

def init_user(email):
    user_folder = f"data/user_{email.replace('@', '_').replace('.', '_')}"
    os.makedirs(user_folder, exist_ok=True)
    
    conn = sqlite3.connect(f'{user_folder}/ma_vie.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS daily_log (
        date TEXT PRIMARY KEY,
        personnes_pechees INTEGER,
        chapitres_lus INTEGER,
        heures_priere REAL,
        minutes_meditation INTEGER,
        heures_etude REAL,
        cours_revises INTEGER,
        satisfaction INTEGER,
        objectif_atteint TEXT,
        depenses REAL,
        encaissements REAL,
        heures_sommeil REAL,
        sport TEXT
    )''')
    conn.commit()
    conn.close()
    
    config = {
        "objectifs": {
            "spirituel": {
                "heures_priere": 1,
                "chapitres_lus": 3,
                "personnes_pechees": 2,
                "minutes_meditation": 20
            },
            "academique": {
                "heures_etude": 4,
                "cours_revises": 3,
                "satisfaction": 4
            }
        },
        "configurer": False
    }
    
    with open(f'{user_folder}/config.json', 'w') as f:
        json.dump(config, f, indent=4)

def load_user_config(email):
    user_folder = f"data/user_{email.replace('@', '_').replace('.', '_')}"
    if os.path.exists(f'{user_folder}/config.json'):
        with open(f'{user_folder}/config.json', 'r') as f:
            return json.load(f)
    return None

def save_user_config(email, config):
    user_folder = f"data/user_{email.replace('@', '_').replace('.', '_')}"
    with open(f'{user_folder}/config.json', 'w') as f:
        json.dump(config, f, indent=4)

# ==================== CSS ====================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    * { font-family: 'Inter', sans-serif; }
    
    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 1.5rem;
        margin-bottom: 2rem;
        text-align: center;
        box-shadow: 0 10px 40px rgba(0,0,0,0.2);
        animation: fadeIn 0.8s ease-out;
    }
    
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(-20px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    .main-header h1 { font-size: 2.5rem; margin: 0; font-weight: 700; }
    .main-header p { margin: 0.5rem 0 0 0; opacity: 0.9; }
    
    .score-card {
        background: linear-gradient(135deg, #1e1e3a 0%, #2d2d4a 100%);
        padding: 1.5rem;
        border-radius: 1rem;
        text-align: center;
        border: 1px solid rgba(255,255,255,0.1);
        transition: transform 0.3s ease;
    }
    .score-card:hover { transform: translateY(-5px); }
    .score-value { font-size: 2.5rem; font-weight: 700; margin: 0.5rem 0; }
    
    .kpi-card {
        background: linear-gradient(135deg, #2d2d4a 0%, #3d3d5a 100%);
        padding: 1rem;
        border-radius: 1rem;
        text-align: center;
        border: 1px solid rgba(255,255,255,0.1);
    }
    .kpi-value { font-size: 1.8rem; font-weight: 700; margin: 0.25rem 0; }
    
    .badge-success { background: linear-gradient(135deg, #10b981 0%, #059669 100%); padding: 0.25rem 0.75rem; border-radius: 2rem; font-size: 0.8rem; display: inline-block; }
    .badge-warning { background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%); padding: 0.25rem 0.75rem; border-radius: 2rem; font-size: 0.8rem; display: inline-block; }
    .badge-danger { background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%); padding: 0.25rem 0.75rem; border-radius: 2rem; font-size: 0.8rem; display: inline-block; }
    
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border: none;
        padding: 0.6rem 1.5rem;
        font-weight: 600;
        border-radius: 0.8rem;
        transition: all 0.3s ease;
    }
    .stButton > button:hover { transform: scale(1.02); box-shadow: 0 5px 20px rgba(102, 126, 234, 0.4); }
    
    .footer {
        text-align: center;
        padding: 2rem;
        margin-top: 3rem;
        background: rgba(30, 30, 58, 0.5);
        border-radius: 1rem;
        font-size: 0.8rem;
    }
    
    hr { border-color: rgba(255,255,255,0.1); }
    
    .user-info {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 0.75rem;
        background: rgba(30, 30, 58, 0.5);
        border-radius: 0.8rem;
        margin-bottom: 1rem;
    }
</style>
""", unsafe_allow_html=True)

# ==================== SESSION ====================
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.user_email = None

# ==================== AUTHENTIFICATION ====================
if not st.session_state.logged_in:
    st.markdown("""
    <div class="main-header">
        <h1>🌟 MA VIE</h1>
        <p>Tableau de Bord Personnel</p>
    </div>
    """, unsafe_allow_html=True)
    
    tab1, tab2 = st.tabs(["🔑 Connexion", "📝 Inscription"])
    
    with tab1:
        with st.form("login_form"):
            email = st.text_input("Email")
            password = st.text_input("Mot de passe", type="password")
            
            if st.form_submit_button("Se connecter", use_container_width=True):
                users = load_users()
                if email in users:
                    if check_password(password, users[email]['password']):
                        st.session_state.logged_in = True
                        st.session_state.user_email = email
                        st.rerun()
                    else:
                        st.error("❌ Mot de passe incorrect")
                else:
                    st.error("❌ Email non trouvé")
    
    with tab2:
        with st.form("register_form"):
            new_email = st.text_input("Email")
            new_password = st.text_input("Mot de passe", type="password")
            confirm_password = st.text_input("Confirmer le mot de passe", type="password")
            
            if st.form_submit_button("Créer mon compte", use_container_width=True):
                if new_password != confirm_password:
                    st.error("❌ Les mots de passe ne correspondent pas")
                elif len(new_password) < 4:
                    st.error("❌ Le mot de passe doit faire au moins 4 caractères")
                else:
                    users = load_users()
                    if new_email in users:
                        st.error("❌ Un compte existe déjà avec cet email")
                    else:
                        users[new_email] = {"password": hash_password(new_password)}
                        save_users(users)
                        init_user(new_email)
                        st.success("✅ Compte créé ! Connecte-toi maintenant.")
    st.stop()

# ==================== CHARGEMENT DES DONNEES UTILISATEUR ====================
user_folder = f"data/user_{st.session_state.user_email.replace('@', '_').replace('.', '_')}"
config = load_user_config(st.session_state.user_email)

# ==================== HEADER ====================
col1, col2 = st.columns([4, 1])
with col2:
    if st.button("🚪 Déconnexion", use_container_width=True):
        st.session_state.logged_in = False
        st.session_state.user_email = None
        st.rerun()

st.markdown(f"""
<div class="user-info">
    <span>👋 Bonjour {st.session_state.user_email.split('@')[0]}</span>
    <span>📅 {datetime.now().strftime('%d/%m/%Y')}</span>
</div>
""", unsafe_allow_html=True)

st.markdown("""
<div class="main-header">
    <h1>🌟 MA VIE - Tableau de Bord Personnel</h1>
    <p>Suis ta progression spirituelle, académique, financière et physique</p>
</div>
""", unsafe_allow_html=True)

# ==================== SIDEBAR ====================
with st.sidebar:
    st.image("https://img.icons8.com/fluency/96/000000/diary.png", width=80)
    st.markdown("## 📋 Navigation")
    
    menu = option_menu(
        menu_title=None,
        options=["✏️ Saisie du jour", "📊 Tableau de bord", "🕊️ Spirituel", "📚 Académique", "💰 Finance", "🏃 Santé", "📁 Historique", "⚙️ Configuration"],
        icons=["pencil-square", "speedometer2", "heart", "book", "cash-stack", "person-walking", "clock-history", "gear"],
        default_index=0,
        styles={
            "container": {"padding": "0!important", "background-color": "transparent"},
            "icon": {"color": "#8b5cf6", "font-size": "1.1rem"},
            "nav-link": {"font-size": "0.9rem", "text-align": "left", "margin": "0.2rem 0", "border-radius": "0.5rem"},
            "nav-link-selected": {"background": "linear-gradient(135deg, #667eea 0%, #764ba2 100%)"},
        }
    )
    
    st.markdown("---")
    st.caption("📌 Remplis tes données chaque soir")
    st.caption(f"📅 {datetime.now().strftime('%A %d %B %Y')}")

# ==================== CONFIGURATION INITIALE ====================
if not config.get("configurer", False):
    st.header("⚙️ Configuration de tes objectifs")
    st.markdown("*Définis tes objectifs personnels. Cette configuration ne sera faite qu'une seule fois.*")
    
    with st.form("config_form"):
        st.subheader("🕊️ Objectifs Spirituels")
        col1, col2 = st.columns(2)
        with col1:
            obj_priere = st.number_input("Heures de prière par jour", min_value=0.0, max_value=24.0, value=1.0, step=0.5)
            obj_chapitres = st.number_input("Chapitres à lire par jour", min_value=0, max_value=20, value=3)
        with col2:
            obj_personnes = st.number_input("Personnes à prêcher par jour", min_value=0, max_value=50, value=2)
            obj_meditation = st.number_input("Minutes de méditation par jour", min_value=0, max_value=120, value=20, step=5)
        
        st.subheader("📚 Objectifs Académiques")
        col1, col2 = st.columns(2)
        with col1:
            obj_etude = st.number_input("Heures d'étude par jour", min_value=0.0, max_value=24.0, value=4.0, step=0.5)
            obj_cours = st.number_input("Cours à réviser par jour", min_value=0, max_value=20, value=3)
        with col2:
            obj_satisfaction = st.slider("Satisfaction cible (1-5)", 1, 5, 4)
        
        if st.form_submit_button("💾 Enregistrer ma configuration", use_container_width=True):
            config = {
                "objectifs": {
                    "spirituel": {
                        "heures_priere": obj_priere,
                        "chapitres_lus": obj_chapitres,
                        "personnes_pechees": obj_personnes,
                        "minutes_meditation": obj_meditation
                    },
                    "academique": {
                        "heures_etude": obj_etude,
                        "cours_revises": obj_cours,
                        "satisfaction": obj_satisfaction
                    }
                },
                "configurer": True
            }
            save_user_config(st.session_state.user_email, config)
            st.success("✅ Configuration enregistrée !")
            st.rerun()
    
    st.stop()

# ==================== PAGE SAISIE ====================
if menu == "✏️ Saisie du jour":
    st.header("📝 Saisie du " + datetime.now().strftime("%d/%m/%Y"))
    
    date_aujourdhui = date.today().isoformat()
    
    conn = sqlite3.connect(f'{user_folder}/ma_vie.db')
    c = conn.cursor()
    c.execute("SELECT date FROM daily_log WHERE date = ?", (date_aujourdhui,))
    existe = c.fetchone()
    conn.close()
    
    if existe:
        st.warning("⚠️ Tu as déjà saisi les données d'aujourd'hui.")
    
    with st.form("daily_form"):
        st.subheader("🕊️ Vie Spirituelle")
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            personnes = st.number_input("Personnes prêchées", min_value=0, value=0)
        with col2:
            chapitres = st.number_input("Chapitres lus", min_value=0, value=0)
        with col3:
            priere = st.slider("Heures de prière", 0.0, 24.0, 0.0, step=0.5)
        with col4:
            meditation = st.slider("Méditation (minutes)", 0, 120, 0, step=5)
        
        st.markdown("---")
        st.subheader("📚 Vie Académique")
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            etude = st.slider("Heures d'étude", 0.0, 24.0, 0.0, step=0.5)
        with col2:
            cours = st.number_input("Cours révisés", min_value=0, value=0)
        with col3:
            satisfaction = st.select_slider("Satisfaction", options=[1, 2, 3, 4, 5], value=3)
        with col4:
            objectif = st.selectbox("Objectif atteint ?", ["Oui", "Partiellement", "Non"])
        
        st.markdown("---")
        st.subheader("💰 Vie Financière")
        col1, col2 = st.columns(2)
        with col1:
            depenses = st.number_input("Dépenses (FCFA)", min_value=0, value=0, step=500)
        with col2:
            encaissements = st.number_input("Encaissements (FCFA)", min_value=0, value=0, step=500)
        
        st.markdown("---")
        st.subheader("🏃 Vie Santé")
        col1, col2 = st.columns(2)
        with col1:
            sommeil = st.slider("Heures de sommeil", 0.0, 24.0, 7.0, step=0.5)
        with col2:
            sport = st.selectbox("Sport pratiqué ?", ["Non", "Oui"])
        
        if st.form_submit_button("💾 Sauvegarder", use_container_width=True):
            conn = sqlite3.connect(f'{user_folder}/ma_vie.db')
            c = conn.cursor()
            c.execute('''INSERT OR REPLACE INTO daily_log 
                         (date, personnes_pechees, chapitres_lus, heures_priere, minutes_meditation,
                          heures_etude, cours_revises, satisfaction, objectif_atteint,
                          depenses, encaissements, heures_sommeil, sport)
                         VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                      (date_aujourdhui, personnes, chapitres, priere, meditation,
                       etude, cours, satisfaction, objectif,
                       depenses, encaissements, sommeil, sport))
            conn.commit()
            conn.close()
            st.success("✅ Données sauvegardées !")
            st.balloons()

# ==================== PAGE TABLEAU DE BORD ====================
elif menu == "📊 Tableau de bord":
    st.header("📊 Tableau de bord")
    
    conn = sqlite3.connect(f'{user_folder}/ma_vie.db')
    df = pd.read_sql_query("SELECT * FROM daily_log ORDER BY date DESC", conn)
    conn.close()
    
    if len(df) == 0:
        st.info("📊 Aucune donnée pour le moment. Commence par saisir ta première journée !")
    else:
        objectifs = config["objectifs"]
        dernier = df.iloc[0]
        
        # Score Spirituel
        s_priere = min(100, (dernier['heures_priere'] / objectifs['spirituel']['heures_priere']) * 100) if objectifs['spirituel']['heures_priere'] > 0 else 0
        s_chapitres = min(100, (dernier['chapitres_lus'] / objectifs['spirituel']['chapitres_lus']) * 100) if objectifs['spirituel']['chapitres_lus'] > 0 else 0
        s_personnes = min(100, (dernier['personnes_pechees'] / objectifs['spirituel']['personnes_pechees']) * 100) if objectifs['spirituel']['personnes_pechees'] > 0 else 0
        s_meditation = min(100, (dernier['minutes_meditation'] / objectifs['spirituel']['minutes_meditation']) * 100) if objectifs['spirituel']['minutes_meditation'] > 0 else 0
        score_spirituel = (s_priere + s_chapitres + s_personnes + s_meditation) / 4                                                 # Score Académique 
        s_etude = min(100, (dernier['heures_etude'] / objectifs['academique']['heures_etude']) * 100) if objectifs['academique']['heures_etude'] > 0 else 0
        s_cours = min(100, (dernier['cours_revises'] / objectifs['academique']['cours_revises']) * 100) if objectifs['academique']['cours_revises'] > 0 else 0
        s_satisfaction = (dernier['satisfaction'] / objectifs['academique']['satisfaction']) * 100 if objectifs['academique']['satisfaction'] > 0 else 0
        score_academique = (s_etude + s_cours + s_satisfaction) / 3
        
        score_global = (score_spirituel + score_academique) / 2
        
        st.markdown(f"""
        <div class="score-card">
            <h3>🏆 Score Global du jour</h3>
            <div class="score-value">{score_global:.0f}/100</div>
            <div style="background: #2d2d4a; border-radius: 1rem; height: 0.5rem;">
                <div style="background: linear-gradient(90deg, #667eea, #764ba2); width: {score_global}%; height: 0.5rem; border-radius: 1rem;"></div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        with col1:
            st.markdown(f"""
            <div class="score-card">
                <h3>🕊️ Score Spirituel</h3>
                <div class="score-value">{score_spirituel:.0f}/100</div>
                <div style="background: #2d2d4a; border-radius: 1rem; height: 0.5rem;">
                    <div style="background: #10b981; width: {score_spirituel}%; height: 0.5rem; border-radius: 1rem;"></div>
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"""
            <div class="score-card">
                <h3>📚 Score Académique</h3>
                <div class="score-value">{score_academique:.0f}/100</div>
                <div style="background: #2d2d4a; border-radius: 1rem; height: 0.5rem;">
                    <div style="background: #f59e0b; width: {score_academique}%; height: 0.5rem; border-radius: 1rem;"></div>
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        # KPIS
        st.markdown("---")
        st.subheader("📊 Indicateurs du jour")
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.markdown(f"""
            <div class="kpi-card">
                <span>🕊️ Prière</span>
                <div class="kpi-value">{dernier['heures_priere']}h</div>
                <small>Objectif: {objectifs['spirituel']['heures_priere']}h</small>
            </div>
            """, unsafe_allow_html=True)
        with col2:
            st.markdown(f"""
            <div class="kpi-card">
                <span>📚 Étude</span>
                <div class="kpi-value">{dernier['heures_etude']}h</div>
                <small>Objectif: {objectifs['academique']['heures_etude']}h</small>
            </div>
            """, unsafe_allow_html=True)
        with col3:
            solde = dernier['encaissements'] - dernier['depenses']
            couleur = "badge-success" if solde >= 0 else "badge-danger"
            st.markdown(f"""
            <div class="kpi-card">
                <span>💰 Solde jour</span>
                <div class="kpi-value">{solde:,.0f} F</div>
                <small class="{couleur}">{'Bénéfice' if solde >= 0 else 'Déficit'}</small>
            </div>
            """, unsafe_allow_html=True)
        with col4:
            st.markdown(f"""
            <div class="kpi-card">
                <span>🏃 Sport</span>
                <div class="kpi-value">{'✅ Oui' if dernier['sport'] == 'Oui' else '❌ Non'}</div>
                <small>Objectif: Bouger chaque jour</small>
            </div>
            """, unsafe_allow_html=True)

# ==================== PAGE SPIRITUEL ====================
elif menu == "🕊️ Spirituel":
    st.header("🕊️ Vie Spirituelle - Évolution")
    
    conn = sqlite3.connect(f'{user_folder}/ma_vie.db')
    df = pd.read_sql_query("SELECT * FROM daily_log ORDER BY date", conn)
    conn.close()
    
    if len(df) < 2:
        st.info("📊 Il te faut au moins 2 jours de données pour voir les courbes d'évolution. Continue à saisir tes journées !")
    else:
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=df['date'], y=df['heures_priere'], name='Heures de prière', mode='lines+markers', line=dict(color='#8b5cf6', width=2)))
        fig.add_trace(go.Scatter(x=df['date'], y=df['personnes_pechees'], name='Personnes prêchées', mode='lines+markers', line=dict(color='#10b981', width=2)))
        fig.add_trace(go.Scatter(x=df['date'], y=df['minutes_meditation'], name='Méditation (min)', mode='lines+markers', line=dict(color='#f59e0b', width=2)))
        fig.add_trace(go.Scatter(x=df['date'], y=df['chapitres_lus'], name='Chapitres lus', mode='lines+markers', line=dict(color='#ef4444', width=2)))
        fig.update_layout(title='Évolution des activités spirituelles', xaxis_title='Date', yaxis_title='Valeur', hovermode='x unified')
        st.plotly_chart(fig, use_container_width=True)
        
        col1, col2 = st.columns(2)
        with col1:
            moyennes = df[['heures_priere', 'personnes_pechees', 'minutes_meditation', 'chapitres_lus']].mean()
            fig_bar = px.bar(x=moyennes.index, y=moyennes.values, title='Moyennes sur la période', labels={'x': '', 'y': 'Moyenne'})
            st.plotly_chart(fig_bar, use_container_width=True)
        with col2:
            st.subheader("📊 Récapitulatif")
            st.write(f"📅 **{len(df)} jours** enregistrés")
            st.write(f"🙏 **Total prière:** {df['heures_priere'].sum():.1f} heures")
            st.write(f"📖 **Total chapitres:** {df['chapitres_lus'].sum()}")
            st.write(f"👥 **Total personnes prêchées:** {df['personnes_pechees'].sum()}")

# ==================== PAGE ACADEMIQUE ====================
elif menu == "📚 Académique":
    st.header("📚 Vie Académique - Évolution")
    
    conn = sqlite3.connect(f'{user_folder}/ma_vie.db')
    df = pd.read_sql_query("SELECT * FROM daily_log ORDER BY date", conn)
    conn.close()
    
    if len(df) < 2:
        st.info("📊 Il te faut au moins 2 jours de données pour voir les courbes d'évolution. Continue à saisir tes journées !")
    else:
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=df['date'], y=df['heures_etude'], name='Heures d\'étude', mode='lines+markers', line=dict(color='#8b5cf6', width=2)))
        fig.add_trace(go.Scatter(x=df['date'], y=df['satisfaction'], name='Satisfaction (1-5)', mode='lines+markers', line=dict(color='#10b981', width=2)))
        fig.add_trace(go.Scatter(x=df['date'], y=df['cours_revises'], name='Cours révisés', mode='lines+markers', line=dict(color='#f59e0b', width=2)))
        fig.update_layout(title='Évolution des activités académiques', xaxis_title='Date', yaxis_title='Valeur', hovermode='x unified')
        st.plotly_chart(fig, use_container_width=True)
        
        col1, col2 = st.columns(2)
        with col1:
            objectifs_counts = df['objectif_atteint'].value_counts()
            fig_pie = px.pie(values=objectifs_counts.values, names=objectifs_counts.index, title='Objectifs atteints', color_discrete_sequence=['#10b981', '#f59e0b', '#ef4444'])
            st.plotly_chart(fig_pie, use_container_width=True)
        with col2:
            st.subheader("📊 Récapitulatif")
            st.write(f"📅 **{len(df)} jours** enregistrés")
            st.write(f"📚 **Total étude:** {df['heures_etude'].sum():.1f} heures")
            st.write(f"✅ **Objectifs atteints:** {len(df[df['objectif_atteint']=='Oui'])}/{len(df)}")

# ==================== PAGE FINANCE ====================
elif menu == "💰 Finance":
    st.header("💰 Vie Financière - Évolution")
    
    conn = sqlite3.connect(f'{user_folder}/ma_vie.db')
    df = pd.read_sql_query("SELECT * FROM daily_log ORDER BY date", conn)
    conn.close()
    
    if len(df) < 2:
        st.info("📊 Il te faut au moins 2 jours de données pour voir les courbes d'évolution. Continue à saisir tes journées !")
    else:
        df['solde'] = df['encaissements'] - df['depenses']
        df['solde_cumule'] = df['solde'].cumsum()
        
        # Graphique dépenses vs encaissements
        fig = go.Figure()
        fig.add_trace(go.Bar(x=df['date'], y=df['depenses'], name='Dépenses', marker_color='#ef4444'))
        fig.add_trace(go.Bar(x=df['date'], y=df['encaissements'], name='Encaissements', marker_color='#10b981'))
        fig.update_layout(title='Dépenses vs Encaissements par jour', xaxis_title='Date', yaxis_title='Montant (FCFA)', barmode='group')
        st.plotly_chart(fig, use_container_width=True)
        
        # Graphique solde cumulé
        fig2 = px.line(df, x='date', y='solde_cumule', title='Évolution de ton solde cumulé', markers=True, color_discrete_sequence=['#8b5cf6'])
        fig2.update_layout(xaxis_title='Date', yaxis_title='Solde cumulé (FCFA)')
        st.plotly_chart(fig2, use_container_width=True)
        
        # Indicateurs
        total_depenses = df['depenses'].sum()
        total_encaissements = df['encaissements'].sum()
        solde_total = total_encaissements - total_depenses
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("💸 Dépenses totales", f"{total_depenses:,.0f} FCFA")
        with col2:
            st.metric("💰 Encaissements totaux", f"{total_encaissements:,.0f} FCFA")
        with col3:
            couleur = "normal" if solde_total >= 0 else "inverse"
            st.metric("📊 Solde total", f"{solde_total:,.0f} FCFA", delta="Positif" if solde_total >= 0 else "Négatif")

# ==================== PAGE SANTE ====================
elif menu == "🏃 Santé":
    st.header("🏃 Vie Santé - Évolution")
    
    conn = sqlite3.connect(f'{user_folder}/ma_vie.db')
    df = pd.read_sql_query("SELECT * FROM daily_log ORDER BY date", conn)
    conn.close()
    
    if len(df) < 2:
        st.info("📊 Il te faut au moins 2 jours de données pour voir les courbes d'évolution. Continue à saisir tes journées !")
    else:
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=df['date'], y=df['heures_sommeil'], name='Heures de sommeil', mode='lines+markers', line=dict(color='#8b5cf6', width=2)))
        fig.update_layout(title='Évolution de ton sommeil', xaxis_title='Date', yaxis_title='Heures', hovermode='x unified')
        st.plotly_chart(fig, use_container_width=True)
        
        col1, col2 = st.columns(2)
        with col1:
            sport_counts = df['sport'].value_counts()
            fig_pie = px.pie(values=sport_counts.values, names=sport_counts.index, title='Proportion sport pratiqué', color_discrete_sequence=['#10b981', '#ef4444'])
            st.plotly_chart(fig_pie, use_container_width=True)
        with col2:
            st.subheader("📊 Récapitulatif santé")
            st.write(f"📅 **{len(df)} jours** enregistrés")
            st.write(f"😴 **Moyenne sommeil:** {df['heures_sommeil'].mean():.1f} heures")
            jours_sport = len(df[df['sport'] == 'Oui'])
            st.write(f"🏃 **Jours avec sport:** {jours_sport}/{len(df)} ({jours_sport/len(df)*100:.0f}%)")

# ==================== PAGE HISTORIQUE ====================
elif menu == "📁 Historique":
    st.header("📁 Historique de tes données")
    
    conn = sqlite3.connect(f'{user_folder}/ma_vie.db')
    df = pd.read_sql_query("SELECT * FROM daily_log ORDER BY date DESC", conn)
    conn.close()
    
    if len(df) > 0:
        # Renommer les colonnes pour plus de clarté
        df_affichage = df.rename(columns={
            'date': '📅 Date',
            'personnes_pechees': '👥 Personnes prêchées',
            'chapitres_lus': '📖 Chapitres lus',
            'heures_priere': '🕊️ Heures prière',
            'minutes_meditation': '🧘 Méditation (min)',
            'heures_etude': '📚 Heures étude',
            'cours_revises': '📝 Cours révisés',
            'satisfaction': '⭐ Satisfaction',
            'objectif_atteint': '🎯 Objectif atteint',
            'depenses': '💸 Dépenses (FCFA)',
            'encaissements': '💰 Encaissements (FCFA)',
            'heures_sommeil': '😴 Heures sommeil',
            'sport': '🏃 Sport'
        })
        
        st.dataframe(df_affichage, use_container_width=True)
        
        # Export
        csv = df.to_csv(index=False)
        st.download_button(
            label="📥 Télécharger toutes mes données (CSV)",
            data=csv,
            file_name=f"ma_vie_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv"
        )
    else:
        st.info("📋 Aucune donnée pour le moment. Commence par saisir ta première journée !")

# ==================== PAGE CONFIGURATION ====================
elif menu == "⚙️ Configuration":
    st.header("⚙️ Modifier mes objectifs")
    
    with st.form("update_config"):
        st.subheader("🕊️ Objectifs Spirituels")
        col1, col2 = st.columns(2)
        with col1:
            obj_priere = st.number_input("Heures de prière par jour", min_value=0.0, max_value=24.0, value=config["objectifs"]["spirituel"]["heures_priere"], step=0.5)
            obj_chapitres = st.number_input("Chapitres à lire par jour", min_value=0, max_value=20, value=config["objectifs"]["spirituel"]["chapitres_lus"])
        with col2:
            obj_personnes = st.number_input("Personnes à prêcher par jour", min_value=0, max_value=50, value=config["objectifs"]["spirituel"]["personnes_pechees"])
            obj_meditation = st.number_input("Minutes de méditation par jour", min_value=0, max_value=120, value=config["objectifs"]["spirituel"]["minutes_meditation"], step=5)
        
        st.subheader("📚 Objectifs Académiques")
        col1, col2 = st.columns(2)
        with col1:
            obj_etude = st.number_input("Heures d'étude par jour", min_value=0.0, max_value=24.0, value=config["objectifs"]["academique"]["heures_etude"], step=0.5)
            obj_cours = st.number_input("Cours à réviser par jour", min_value=0, max_value=20, value=config["objectifs"]["academique"]["cours_revises"])
        with col2:
            obj_satisfaction = st.slider("Satisfaction cible (1-5)", 1, 5, config["objectifs"]["academique"]["satisfaction"])
        
        if st.form_submit_button("💾 Mettre à jour mes objectifs", use_container_width=True):
            config["objectifs"]["spirituel"] = {
                "heures_priere": obj_priere,
                "chapitres_lus": obj_chapitres,
                "personnes_pechees": obj_personnes,
                "minutes_meditation": obj_meditation
            }
            config["objectifs"]["academique"] = {
                "heures_etude": obj_etude,
                "cours_revises": obj_cours,
                "satisfaction": obj_satisfaction
            }
            save_user_config(st.session_state.user_email, config)
            st.success("✅ Objectifs mis à jour !")
            st.rerun()

# ==================== FOOTER ====================
st.markdown("""
<div class="footer">
    <p>🌟 Ma Vie - Tableau de Bord Personnel | Une application pour mieux vivre sa vie</p>
    <p style="font-size: 0.7rem;">Remplis tes données chaque soir pour suivre ta progression</p>
</div>
""", unsafe_allow_html=True)