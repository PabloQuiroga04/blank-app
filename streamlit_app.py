# streamlit_login_dashboard.py
# Demo login for "Dashboard de Robos a Transeúntes CDMX (2016-2025)"
# Single-file Streamlit app with role-based access (admin / police / public)
# Demo credentials (only for testing):
#   admin   / admin123
#   police  / police123
#   public  / public123

import streamlit as st
import hashlib
import pandas as pd
import time

st.set_page_config(page_title="Login - Dashboard Robos CDMX", layout="wide")

# -------------------------
# Helper: password hashing
# -------------------------

def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def verify_password(password: str, hashed: str) -> bool:
    return hash_password(password) == hashed

# -------------------------
# Demo credentials (FOR LOCAL/TESTING ONLY)
# In production, move credentials to st.secrets or an auth provider
# -------------------------
users_db = {
    "admin": {"role": "admin", "pw_hash": hash_password("admin123")},
    "police": {"role": "police", "pw_hash": hash_password("police123")},
    "public": {"role": "public", "pw_hash": hash_password("public123")},
}

# If you want to provide credentials via st.secrets, this will merge them
# Example st.secrets structure (in .streamlit/secrets.toml):
# [credentials]
# admin = { role = "admin", password = "otroPW" }
# police = { role = "police", password = "pwPolice" }
# public = { role = "public", password = "pwPublic" }

if "credentials" in st.secrets:
    for user, data in st.secrets["credentials"].items():
        pw = data.get("password", "")
        role = data.get("role", "public")
        if pw:
            users_db[user] = {"role": role, "pw_hash": hash_password(pw)}

# -------------------------
# Session state initialization
# -------------------------
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.username = None
    st.session_state.role = None

# -------------------------
# Pages / role content
# -------------------------

def login_form():
    st.sidebar.title("Ingresar")
    with st.sidebar.form("login_form", clear_on_submit=False):
        username = st.text_input("Usuario")
        password = st.text_input("Contraseña", type="password")
        submitted = st.form_submit_button("Iniciar sesión")
        if submitted:
            if username in users_db and verify_password(password, users_db[username]["pw_hash"]):
                st.session_state.logged_in = True
                st.session_state.username = username
                st.session_state.role = users_db[username]["role"]
                st.sidebar.success(f"Sesión iniciada como {username} ({st.session_state.role})")
            else:
                st.sidebar.error("Usuario o contraseña incorrectos")


def logout_button():
    if st.sidebar.button("Cerrar sesión"):
        st.session_state.logged_in = False
        st.session_state.username = None
        st.session_state.role = None
        st.sidebar.info("Sesión cerrada")
        time.sleep(0.2)
        st.experimental_rerun()


def admin_dashboard():
    st.title("Panel — Administrador")
    st.markdown("**Acceso:** total — salud del sistema, modelos y configuración.")
    st.subheader("Estado del sistema")
    st.metric("Workers activos", 4)
    st.metric("Última actualización modelos", "2025-11-24 12:00")
    st.write("\n")
    st.subheader("Gestión de usuarios (demo)")
    df_users = pd.DataFrame([
        {"usuario": u, "rol": d["role"]} for u, d in users_db.items()
    ])
    st.dataframe(df_users)


def police_dashboard():
    st.title("Panel — Policía")
    st.markdown("**Acceso:** cuadrantes, predicción táctica, mapas operativos.")
    st.subheader("Vista rápida de cuadrantes")
    st.write("(Aquí irían mapas de calor, clusters y predicciones tácticas)")
    # placeholder sample map
    df = pd.DataFrame({"lat": [19.43, 19.40, 19.44], "lon": [-99.13, -99.15, -99.12]})
    st.map(df)


def public_dashboard():
    st.title("Panel — Público")
    st.markdown("**Acceso:** versión informativa sin datos sensibles.")
    st.subheader("KPIs generales")
    st.metric("Promedio diario de robos (2016-2025)", "27")
    st.write("Contenido explicativo y visualizaciones no sensibles.")
    st.info("Este modo oculta información granular para proteger a las víctimas y operaciones policiales.")

# -------------------------
# Main layout
# -------------------------

st.sidebar.title("Dashboard Robos a Transeúntes — CDMX")
st.sidebar.write("Inicia sesión para ver contenido restringido según tu rol.")

if not st.session_state.logged_in:
    login_form()
    st.sidebar.markdown("---")
    st.sidebar.write("Si deseas probar el demo, utiliza las credenciales indicadas en el archivo.")
    st.write("# Bienvenido\nEste es un prototipo del sistema de login.\n\nInicia sesión desde la barra lateral.")
else:
    st.sidebar.success(f"Conectado: {st.session_state.username} — {st.session_state.role}")
    logout_button()

    # Role-based routing
    role = st.session_state.role
    if role == "admin":
        admin_dashboard()
    elif role == "police":
        police_dashboard()
    else:
        public_dashboard()

# -------------------------
# Notes and security
# -------------------------
st.sidebar.markdown("---")
st.sidebar.subheader("Notas de seguridad")
st.sidebar.write("\n- Este ejemplo **no** es seguro para producción tal cual.\n- Para producción, use un proveedor de autenticación (OAuth, LDAP, Keycloak, Auth0) o almacene credenciales en st.secrets y cifre contraseñas.\n- Use HTTPS y despliegue dentro de una red protegida.")
