import io
import json
import os
import sqlite3
import html
import hmac
from datetime import datetime, timezone, date
import cv2
import numpy as np
import pandas as pd
import qrcode
import streamlit as st
from pyzbar.pyzbar import decode

# Integración del Motor de Desentropía de Fase Soberana (MonkeyBackend V3.2) y Capa 4 TimeContractAureo
from monkey_backend_v3_2_3 import MonkeyBackendV3_2, Beatclock, TimeContractAureo

# --- NÚCLEO ESTRUCTURAL Y CONFIGURACIÓN ---
st.set_page_config(page_title="BABILON // Biblioteca Digital Tokenizada", layout="wide")

# --- ESTILO SERAPHIX // BABYLON — ARENA MODERNO CON ALTO CONTRASTE ---
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;600;700&family=Space+Grotesk:wght@400;500;600;700&display=swap');

:root {
    --sand-bg: #12100d;
    --sand-panel: #191510;
    --sand-input: #14110d;
    --sand-border: #6e5628;
    --sand-gold: #e3b857;
    --sand-cream: #f3e6ca;
    --sand-muted: #b6a27d;
    --serapeum-teal: #22c1b3;
    --serapeum-teal-bg: #0c2426;
}

[data-testid="stAppViewContainer"],
[data-testid="stHeader"],
[data-testid="stSidebar"],
.stApp {
    background-color: #12100d !important;
    background-image:
        radial-gradient(circle at 14% 10%, rgba(227, 184, 87, 0.08), transparent 40%),
        radial-gradient(circle at 86% 88%, rgba(34, 193, 179, 0.06), transparent 42%),
        linear-gradient(rgba(227, 184, 87, 0.03) 1px, transparent 1px),
        linear-gradient(90deg, rgba(227, 184, 87, 0.03) 1px, transparent 1px) !important;
    background-size: 100% 100%, 100% 100%, 40px 40px, 40px 40px !important;
    color: #f3e6ca !important;
}

[data-testid="stSidebar"] {
    background-color: #15120e !important;
    border-right: 1px solid #5e4921 !important;
}

html, body, [class*="st-"], p, label, span, div, li, caption, small {
    font-family: 'Space Grotesk', sans-serif !important;
    color: #ecdcb9 !important;
}

h1, h2, h3, h4, h5, h6, .stMarkdown h1, .stMarkdown h2, .stMarkdown h3 {
    font-family: 'Space Grotesk', sans-serif !important;
    font-weight: 700 !important;
    color: #f3c969 !important;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    border-left: 3px solid #22c1b3;
    border-radius: 6px 2px 2px 6px;
    padding-left: 12px;
}

/* Pestañas modernas con acento dorado y turquesa */
[data-baseweb="tab-list"] {
    gap: 6px !important;
    border-bottom: 1.5px solid #6e5628 !important;
    background-color: #17130f !important;
    padding: 6px 8px !important;
    border-radius: 10px !important;
}

[data-baseweb="tab"] {
    background-color: #1d1812 !important;
    color: #c9b286 !important;
    border: 1px solid #4c3b1c !important;
    border-radius: 8px !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 0.72rem !important;
    font-weight: 600;
    letter-spacing: 0.04em;
    padding: 8px 13px !important;
    transition: all 0.15s ease-in-out;
}

[data-baseweb="tab"]:hover {
    border-color: #e3b857 !important;
    color: #f7df9f !important;
}

[aria-selected="true"][data-baseweb="tab"] {
    background: linear-gradient(180deg, #2b2215 0%, #1d170f 100%) !important;
    color: #f6d584 !important;
    border: 1px solid #e3b857 !important;
    border-top: 2.5px solid #22c1b3 !important;
    box-shadow: 0 0 12px rgba(227, 184, 87, 0.22) !important;
}

/* Contenedores, formularios y tablas */
[data-testid="stForm"], [data-testid="stExpander"], .stDataFrame, [data-testid="stFileUploaderDropzone"] {
    background-color: #191510 !important;
    border: 1px solid #5e4921 !important;
    border-left: 3px solid #e3b857 !important;
    border-radius: 12px !important;
    padding: 10px !important;
    box-shadow: 0 6px 20px rgba(0, 0, 0, 0.35);
}

/* Entradas, selectores y áreas de texto */
input, textarea, [data-baseweb="select"] > div, [data-baseweb="input"] > div {
    background-color: #13100c !important;
    color: #f4e8ce !important;
    border: 1px solid #5e4921 !important;
    border-radius: 8px !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 0.84rem !important;
    font-weight: 500;
}

input::placeholder, textarea::placeholder {
    color: #9e8a66 !important;
    opacity: 0.9 !important;
}

input:focus, textarea:focus {
    border-color: #e3b857 !important;
    box-shadow: 0 0 0 1px rgba(227, 184, 87, 0.35) !important;
}

/* Menús desplegables, popovers y calendarios en oscuro para evitar texto claro sobre blanco */
[data-baseweb="popover"],
[data-baseweb="popover"] > div,
[data-baseweb="menu"],
[role="listbox"],
[data-baseweb="calendar"],
[data-baseweb="calendar"] * {
    background-color: #191510 !important;
    color: #f3e6ca !important;
    border-color: #5e4921 !important;
}

[role="option"],
[data-baseweb="menu"] li {
    background-color: #191510 !important;
    color: #f3e6ca !important;
}

[role="option"]:hover,
[role="option"][aria-selected="true"],
[data-baseweb="menu"] li:hover {
    background-color: #2c2316 !important;
    color: #f6d584 !important;
}

[data-baseweb="calendar"] [aria-selected="true"] {
    background-color: #e3b857 !important;
    color: #17120b !important;
}

/* Botones principales dorados tipo Serapeum moderno */
button, .stButton > button, .stDownloadButton > button, [data-testid="stBaseButton-formSubmit"] > button {
    background: linear-gradient(135deg, #e7be62 0%, #c89636 100%) !important;
    color: #17120b !important;
    border: 1px solid #f2cf7c !important;
    border-radius: 8px !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 0.74rem !important;
    font-weight: 700 !important;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    padding: 8px 16px !important;
    box-shadow: 0 3px 12px rgba(200, 150, 54, 0.25);
    transition: all 0.15s ease-in-out;
}

button *, .stButton > button *, .stDownloadButton > button *, [data-testid="stBaseButton-formSubmit"] > button * {
    color: #17120b !important;
}

button:hover, .stButton > button:hover, .stDownloadButton > button:hover, [data-testid="stBaseButton-formSubmit"] > button:hover {
    background: linear-gradient(135deg, #22c1b3 0%, #168f84 100%) !important;
    color: #071414 !important;
    border-color: #6cebe0 !important;
    box-shadow: 0 4px 16px rgba(34, 193, 179, 0.32);
}

button:hover *, .stButton > button:hover *, .stDownloadButton > button:hover *, [data-testid="stBaseButton-formSubmit"] > button:hover * {
    color: #071414 !important;
}

/* Alertas con contraste turquesa-arena */
[data-testid="stAlert"],
[data-testid="stNotification"],
div[data-baseweb="notification"] {
    background-color: #0c2426 !important;
    color: #c8f7f2 !important;
    border-radius: 10px !important;
    border: 1px solid #1f6b64 !important;
    border-left: 4px solid #22c1b3 !important;
}

[data-testid="stAlert"] *,
[data-testid="stNotification"] *,
div[data-baseweb="notification"] * {
    color: #c8f7f2 !important;
}

/* Tarjeta de lectura tipo papiro (fondo claro => texto oscuro garantizado) */
.babilon-paper,
.babilon-paper * {
    background-color: #f4ebd7 !important;
    color: #1b1610 !important;
    font-family: "Georgia", serif !important;
}

code, pre, [data-testid="stCodeBlock"] {
    font-family: 'JetBrains Mono', monospace !important;
    color: #6cebe0 !important;
    background-color: #11191a !important;
    border: 1px solid #275a56 !important;
    border-radius: 8px !important;
}

hr {
    border: none !important;
    height: 1.5px !important;
    border-radius: 999px !important;
    background: linear-gradient(90deg, #5e4921, #e3b857, #22c1b3, #5e4921) !important;
}
</style>
""", unsafe_allow_html=True)


DB_FILE = "babilon_ledger.db"

POEMA_AUREO_M0_DEFAULT = [
    "Con fuerza y bravura, con discreta amargura, porta una armadura que su alma tortura...",
    "Con ternura usurpa el espacio que el dolor, sin ella con completa soltura ocupa...",
    "Con tinta y sangre el dolor en su piel se tatúa, con aguja en su carne su pasión perpetúa...",
    "De mirada gatuna que en sus ojos acuna lagunas de mieles oscuras...",
    "Ella es la crisálida y yo la oruga, que en vez de alas prefería su cuna...",
    "Ella que en su risa captura lo que los ojos censuran, lo que ante el alma no se oculta...",
    "En sus labios se alojan las uvas, de donde el más fino vino obtiene dulzura...",
    "Es cura de fatua cordura y cual sangre en mis venas circula, y por ellas la poesía continúa...",
    "Es mía la culpa y la condena, no de ella, yo fui El Poeta, ella tan solo la Musa...",
    "Es primavera que pulula con frescura, es otoño y hojas de ojos se derraman y mudan...",
    "Estrella que guía en la bruma, la brújula que aparta las dudas, la que señala la ruta...",
    "La bruja del cuento que embruja a quien incauto su nombre conjura...",
    "La estela que veloz se fuga dejando heridas que no suturan...",
    "La exquisita tortura de quien naufraga en su mirada y encuentra lujuria...",
    "Mancuerna de fosos, centellas gemelas que en el cosmos fulguran...",
    "Nada en el mundo está a su altura, ni el pulso de Miguel Ángel, ni la pluma de Neruda...",
    "No pregunten si el pecado valió la penuria, yo sería Sócrates si ella fuese cicuta...",
    "Por más que huya y se oculta, no hay fuga de lo que con fuego en el alma se incuba...",
    "Si es baile es finura y estructura, áurea cuando es pintura, dura si se habla de literatura...",
    "Si sus labios mi nombre murmuran, si algún día me conjura, que veloz mi alma a ella acuda...",
    "Su rara realeza de heroica figura, divina belleza de humilde postura...",
    "Sus pisadas tal vez sean diminutas, pero donde pisa los cielos se inmutan...",
    "Un canto para cada desvelo de la luna, un soneto del amor que jamás se consuma...",
    "Yo la amaba y no me importaba ser su puta, sin derechos ni disputas..."
]

def get_db_connection():
    conn = sqlite3.connect(DB_FILE, timeout=15.0)
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA foreign_keys=ON;")
    return conn

@st.cache_resource
def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    # Ledger unificado para trazabilidad de Trayector O(1) con Timestamp Soberano (After E.L.I.)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS babilon_ledger (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tipo TEXT, 
            tash TEXT,
            token TEXT,
            token_padre TEXT,
            token_abuelo TEXT,
            serial_o1 TEXT,
            datos_json TEXT,
            timestamp TEXT
        )
    """)
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_token ON babilon_ledger(token);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_padre ON babilon_ledger(token_padre);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_abuelo ON babilon_ledger(token_abuelo);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_tipo ON babilon_ledger(tipo);")
    conn.commit()
    conn.close()

init_db()

@st.cache_data(show_spinner=False)
def cargar_ledger_completo():
    conn = get_db_connection()
    df = pd.read_sql_query("SELECT * FROM babilon_ledger ORDER BY id ASC", conn)
    conn.close()
    return df.to_dict('records')

def insertar_registro(tipo, tash, token, datos_json, timestamp_eli="", token_padre="", token_abuelo="", serial_o1=""):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO babilon_ledger (tipo, tash, token, token_padre, token_abuelo, serial_o1, datos_json, timestamp)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (tipo, tash, token, token_padre, token_abuelo, serial_o1, datos_json, timestamp_eli))
    conn.commit()
    conn.close()
    cargar_ledger_completo.clear()

def borrar_token_db(token_str, cascada=True):
    conn = get_db_connection()
    cursor = conn.cursor()
    if cascada:
        cursor.execute("SELECT tipo FROM babilon_ledger WHERE token = ?", (token_str,))
        row = cursor.fetchone()
        if row:
            tipo = row[0]
            if tipo == "CURADOR":
                cursor.execute("DELETE FROM babilon_ledger WHERE token_abuelo = ?", (token_str,))
                cursor.execute("DELETE FROM babilon_ledger WHERE token_padre = ?", (token_str,))
            elif tipo == "LIBRO":
                cursor.execute("DELETE FROM babilon_ledger WHERE token_padre = ?", (token_str,))
    cursor.execute("DELETE FROM babilon_ledger WHERE token = ?", (token_str,))
    conn.commit()
    conn.close()
    cargar_ledger_completo.clear()

def buscar_registro(query_target):
    query_target = query_target.strip()
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM babilon_ledger 
        WHERE token = ? OR tash = ? 
        LIMIT 1
    """, (query_target, query_target))
    row = cursor.fetchone()
    if row:
        cols = [d[0] for d in cursor.description]
        res = dict(zip(cols, row))
    else:
        res = None
    conn.close()
    return res

# Inicialización de Backend con la Capa 4 TimeContractAureo sobre MonkeyBackendV3_2
if "backend" not in st.session_state:
    st.session_state["backend"] = TimeContractAureo()
backend: TimeContractAureo = st.session_state["backend"]

st.title("🏛️ BABILON: Repositorio Invariante de Identidad Literaria")
st.caption("Operando bajo la Ley de Conservación de la Identidad (Teorema de Torres) - Tiempo After E.L.I.")

tabs = st.tabs([
    "1. Identidad (Curador)", 
    "2. Sustrato Base (Libro)", 
    "3. Desentropía (Páginas)", 
    "4. Memoria (Ledger)", 
    "5. Laplace (Auditoría)",
    "6. Biblioteca",
    "7. Time Contract: Áureo (Obra 1001)"
])

# =========================================================================
# TAB 1: IDENTIDAD (CURADOR) - M0 Humano
# =========================================================================
with tabs[0]:
    st.subheader("Registro de Momentum Natural: Identidad del Curador")
    with st.form("form_curador"):
        c1, c2 = st.columns(2)
        with c1:
            cur_nombre = st.text_input("Nombre Completo:")
            cur_profesion = st.text_input("Profesión:")
            cur_edad = st.number_input("Edad:", min_value=18, step=1)
        with c2:
            cur_fecha_nac = st.date_input(
                "Fecha de Nacimiento:",
                min_value=date(1927, 1, 1),
                max_value=date.today()
            )
            cur_nacionalidad = st.text_input("Nacionalidad:")
            cur_libro = st.text_input("Libro Favorito:")
        
        btn_curador = st.form_submit_button("Sellar Identidad de Curador")
        if btn_curador and cur_nombre:
            datos = {
                "Nombre": cur_nombre, "Profesion": cur_profesion, "Edad": cur_edad,
                "Nacimiento": str(cur_fecha_nac), "Nacionalidad": cur_nacionalidad, "LibroFav": cur_libro
            }
            payload = json.dumps(datos)
            res_emitir = backend.emitir(payload)
            tash = f"{res_emitir[0]}|TICK_FIRMA:{res_emitir[5]}"
            token = res_emitir[1]
            time_after_eli = res_emitir[4]
            
            insertar_registro("CURADOR", tash, token, payload, timestamp_eli=time_after_eli)
            st.success(f"✅ Identidad de Curador sellada (Time After E.L.I.). TOKEN: {token}")
            st.rerun()

# =========================================================================
# TAB 2: SUSTRATO BASE (LIBRO) - M0 Obra
# =========================================================================
with tabs[1]:
    st.subheader("Ficha Bibliográfica y Trazabilidad Estructural")
    
    ledger_actual_t2 = cargar_ledger_completo()
    lista_curadores_t2 = [x["token"] for x in ledger_actual_t2 if x["tipo"] == "CURADOR"]
    
    with st.form("form_libro"):
        token_curador_input = st.selectbox("Token del Curador (Firma de Responsabilidad):", options=lista_curadores_t2 if lista_curadores_t2 else ["--- SIN CURADORES REGISTRADOS ---"])
        
        c1, c2 = st.columns(2)
        with c1:
            lib_titulo = st.text_input("Título de la Obra:")
            lib_autor = st.text_input("Autor Original:")
            lib_fecha_texto = st.text_input("Fecha de Texto (Ej. Siglo VIII a.C.):")
        with c2:
            lib_fecha_edicion = st.text_input("Fecha de Edición:")
            lib_fuente = st.text_input("Fuente / Repositorio (Ej. Perseus Digital Library):")
            lib_lugar = st.text_input("Lugar de Origen:")
            lib_total_pag = st.number_input("Total de Páginas / Segmentos:", min_value=1, step=1)
        
        btn_libro = st.form_submit_button("Tokenizar Ficha Bibliográfica")
        if btn_libro and lib_titulo and lib_autor and token_curador_input and token_curador_input != "--- SIN CURADORES REGISTRADOS ---":
            curador_db = buscar_registro(token_curador_input)
            if curador_db and curador_db['tipo'] == 'CURADOR':
                datos = {
                    "Titulo": lib_titulo,
                    "Autor": lib_autor, "FechaTexto": lib_fecha_texto, "FechaEdicion": lib_fecha_edicion,
                    "Fuente": lib_fuente, "Lugar": lib_lugar, "TotalPaginas": lib_total_pag
                }
                payload = json.dumps(datos)
                res_emitir = backend.emitir(payload)
                tash = f"{res_emitir[0]}|TICK_FIRMA:{res_emitir[5]}"
                token = res_emitir[1]
                time_after_eli = res_emitir[4]
                
                insertar_registro("LIBRO", tash, token, payload, timestamp_eli=time_after_eli, token_padre=token_curador_input)
                st.success(f"✅ Ficha Bibliográfica sellada. TOKEN: {token}")
                st.rerun()
            else:
                st.error("Token de Curador inválido o no encontrado.")
        elif btn_libro and token_curador_input == "--- SIN CURADORES REGISTRADOS ---":
            st.error("Debe registrar al menos un curador en la Pestaña 1 antes de tokenizar un libro.")
        elif btn_libro:
            st.warning("El Título y el Autor son campos obligatorios.")

# =========================================================================
# TAB 3: DESENTROPÍA (PÁGINAS) - Mn Observado
# =========================================================================
with tabs[2]:
    st.subheader("Curación de Páginas y Preservación de Alfabetos")
    st.info("Sustrato Invariante: Pega aquí la transcripción exacta sin alterar el formato Unicode.")
    
    ledger_actual_t3 = cargar_ledger_completo()
    lista_curadores_t3 = [x["token"] for x in ledger_actual_t3 if x["tipo"] == "CURADOR"]
    
    libros_dict_t3 = {}
    for x in ledger_actual_t3:
        if x["tipo"] == "LIBRO":
            d = json.loads(x["datos_json"])
            lbl = f"{d.get('Titulo', 'Sin Título')} - {d.get('Autor', '')} ({x['token'][:8]}...)"
            libros_dict_t3[lbl] = x["token"]
            
    c1_out, c2_out = st.columns(2)
    with c1_out:
        pag_token_curador = st.selectbox("Token del Curador:", options=lista_curadores_t3 if lista_curadores_t3 else ["--- SIN CURADORES REGISTRADOS ---"])
    with c2_out:
        pag_token_libro_lbl = st.selectbox("Obra a Curar (Token del Libro):", options=list(libros_dict_t3.keys()) if libros_dict_t3 else ["--- SIN LIBROS REGISTRADOS ---"])
        pag_token_libro = libros_dict_t3.get(pag_token_libro_lbl, "--- SIN LIBROS REGISTRADOS ---")

    paginas_disponibles = []
    paginas_ocupadas = []
    if pag_token_libro != "--- SIN LIBROS REGISTRADOS ---":
        libro_seleccionado = buscar_registro(pag_token_libro)
        if libro_seleccionado:
            datos_lib = json.loads(libro_seleccionado["datos_json"])
            total_pag = int(datos_lib.get("TotalPaginas", 0))
            paginas_ocupadas = [
                int(json.loads(p["datos_json"]).get("NumeroPagina", 0))
                for p in ledger_actual_t3 
                if p["tipo"] == "PAGINA" and p["token_padre"] == pag_token_libro
            ]
            paginas_disponibles = [p for p in range(1, total_pag + 1) if p not in paginas_ocupadas]

    with st.form("form_pagina"):
        if paginas_disponibles:
            pag_numero = st.selectbox("Número de Página Disponible (Serial O(1)):", options=paginas_disponibles)
        else:
            st.info("Todas las páginas de esta obra han sido curadas o carece de volumen definido.")
            pag_numero = st.number_input("Número de Página Manual (Para expansiones):", min_value=1, step=1)
            
        pag_texto = st.text_area("Texto en Idioma Original (Ej. Griego Homérico):", height=200)
        
        btn_pagina = st.form_submit_button("Inyectar Desentropía de Página")
        
        if btn_pagina:
            if pag_texto and pag_token_libro != "--- SIN LIBROS REGISTRADOS ---" and pag_token_curador != "--- SIN CURADORES REGISTRADOS ---":
                if int(pag_numero) in paginas_ocupadas:
                    st.error(f"Deficiencia Estructural: La página #{pag_numero} ya fue emitida para este libro.")
                else:
                    libro_db = buscar_registro(pag_token_libro)
                    curador_db = buscar_registro(pag_token_curador)
                    
                    if libro_db and curador_db:
                        datos = {"NumeroPagina": int(pag_numero), "Texto": pag_texto}
                        payload = json.dumps(datos)
                        res_emitir = backend.emitir(payload)
                        tash = f"{res_emitir[0]}|TICK_FIRMA:{res_emitir[5]}"
                        token = res_emitir[1]
                        time_after_eli = res_emitir[4]
                        
                        insertar_registro(
                            "PAGINA", tash, token, payload,
                            timestamp_eli=time_after_eli,
                            token_padre=pag_token_libro,
                            token_abuelo=pag_token_curador,
                            serial_o1=str(pag_numero)
                        )
                        st.success(f"✅ Página #{pag_numero} sellada criptográficamente. TOKEN: {token}")
                        st.rerun()
                    else:
                        st.error("Tokens de Padre (Libro) o Abuelo (Curador) no válidos.")
            elif btn_pagina:
                st.error("Faltan registrar identidades base (Curador o Libro) o el texto original.")

# =========================================================================
# TAB 4: MEMORIA (LEDGER)
# =========================================================================
with tabs[3]:
    st.subheader("Ledger de Tokens Invariantes")
    ledger_data = cargar_ledger_completo()
    
    if ledger_data:
        df_ledger = pd.DataFrame(ledger_data)
        st.dataframe(df_ledger, use_container_width=True)
        
        st.markdown("### Acciones de Operación")
        c1, c2, c3 = st.columns(3)
        with c1:
            token_sel = st.selectbox("Seleccionar Token:", df_ledger["token"].tolist())
        with c2:
            if st.button("Generar y Mostrar QR"):
                row = next((item for item in ledger_data if item["token"] == token_sel), None)
                if row:
                    qr_str = f"{row['tash']}@{row['token']}"
                    img = qrcode.make(qr_str)
                    buf = io.BytesIO()
                    img.save(buf, format="PNG")
                    st.image(buf.getvalue(), width=200, caption=f"QR {row['tipo']}")
        with c3:
            if st.button("Borrar Token Seleccionado"):
                borrar_token_db(token_sel, cascada=True)
                st.success("Token y entidades asociadas eliminados del Ledger.")
                st.rerun()
                
        json_str = json.dumps(ledger_data, indent=4)
        st.download_button("Descargar Ledger Completo (JSON)", json_str, "babilon_ledger.json", "application/json")
    else:
        st.info("El ledger de Babilon está vacío.")

# =========================================================================
# TAB 5: LAPLACE (AUDITORÍA Y TRAZABILIDAD CRIPTOGRÁFICA)
# =========================================================================
with tabs[4]:
    st.subheader("Demonio de Laplace: Reversión del Trayector (ΣΔΦ)")
    
    col_lector, col_manual = st.columns(2)
    with col_lector:
        up_file = st.file_uploader("Escanear QR de Identidad:", type=["png", "jpg"])
    with col_manual:
        hash_manual = st.text_input("O ingresar Token / TASH manualmente:")
        
    query_target = None
    
    if up_file:
        file_bytes = np.asarray(bytearray(up_file.read()), dtype=np.uint8)
        img_cv = cv2.imdecode(file_bytes, 1)
        decoded = decode(img_cv)
        if decoded:
            data = decoded[0].data.decode("utf-8").strip()
            if "@" in data:
                tash_part, token_part = data.split("@", 1)
                query_target = token_part.strip()
            else:
                query_target = data
                
    if hash_manual:
        raw_in = hash_manual.strip()
        if "@" in raw_in:
            _, token_part = raw_in.split("@", 1)
            query_target = token_part.strip()
        else:
            query_target = raw_in
        
    if query_target:
        registro = buscar_registro(query_target)
        if registro:
            tash_registro = registro["tash"]
            token_registro = registro["token"]
            es_valido, msg_crypto, datos_descifrados = backend.verificar_y_descifrar(tash_registro, token_registro)

            if es_valido:
                st.success(f"🎯 SOBERANÍA CRIPTOGRÁFICA VERIFICADA — Tipo de Identidad: **{registro['tipo']}**")
                st.caption(f"🔒 Firma HMAC-SHA256 y descifrado AES-256-GCM auténticos: {msg_crypto}")
                
                stored_data = json.loads(registro['datos_json'])
                if datos_descifrados == stored_data:
                    st.info("🛡️ Invarianza Confirmada: Los datos en el Ledger coinciden byte a byte con el sustrato cifrado.")
                else:
                    st.warning("⚠️ Alerta de Integridad: Se detectó divergencia entre el Ledger local y el payload cifrado.")
                
                datos_mostrar = datos_descifrados
            else:
                st.error(f"❌ FALLO DE AUDITORÍA CRIPTOGRÁFICA: {msg_crypto}")
                datos_mostrar = json.loads(registro['datos_json'])
            
            if registro['tipo'] == 'PAGINA':
                st.markdown("### Contenido del Sustrato (Página)")
                st.write(f"**Página Número:** {datos_mostrar.get('NumeroPagina')}")
                st.code(datos_mostrar.get('Texto'), language="text")
                
                st.markdown("### Trazabilidad Ascendente (Padres)")
                libro_padre = buscar_registro(registro['token_padre'])
                curador_abuelo = buscar_registro(registro['token_abuelo'])
                
                if libro_padre:
                    st.info(f"📚 **Libro Origen:** {json.loads(libro_padre['datos_json']).get('Titulo', 'Sin Titulo')} - {json.loads(libro_padre['datos_json']).get('Autor')} (Token: {registro['token_padre'][:10]}...)")
                if curador_abuelo:
                    st.warning(f"✒️ **Curador Responsable:** {json.loads(curador_abuelo['datos_json']).get('Nombre')} (Token: {registro['token_abuelo'][:10]}...)")
                    
            elif registro['tipo'] == 'LIBRO':
                st.markdown("### Metadatos de la Obra")
                st.json(datos_mostrar)
                
                st.markdown("### Trazabilidad Descendente (Páginas Tokenizadas)")
                ledger = cargar_ledger_completo()
                paginas = [p for p in ledger if p['token_padre'] == registro['token']]
                if paginas:
                    df_pags = pd.DataFrame(paginas)[['serial_o1', 'token', 'timestamp']]
                    st.dataframe(df_pags)
                else:
                    st.write("No hay páginas curadas para este libro aún.")
                    
            elif registro['tipo'] == 'CURADOR':
                st.markdown("### Identidad del Curador")
                st.json(datos_mostrar)
                
                st.markdown("### Historial de Curación (Obras bajo su firma)")
                ledger = cargar_ledger_completo()
                libros = [l for l in ledger if l['token_padre'] == registro['token']]
                if libros:
                    df_libs = pd.DataFrame(libros)[['token', 'timestamp']]
                    st.dataframe(df_libs)
                else:
                    st.write("Este curador aún no tiene obras asignadas.")
            elif registro['tipo'] in ('CONTRATO_AUREO', 'VARIACION_AUREA'):
                st.markdown("### Metadatos del Contrato Áureo")
                resumen_sin_clave = {k: v for k, v in datos_mostrar.items() if k not in ("clave_temporal", "semilla_iso_gdl")}
                st.json(resumen_sin_clave)
                
                # Trazabilidad Ascendente (Libro Base y/o Curador)
                st.markdown("### Trazabilidad Ascendente (Sustrato Base / Curador)")
                if registro['token_padre']:
                    entidad_padre = buscar_registro(registro['token_padre'])
                    if entidad_padre:
                        d_padre = json.loads(entidad_padre['datos_json'])
                        if entidad_padre['tipo'] == 'LIBRO':
                            st.info(f"📚 **Libro Base Indexado:** {d_padre.get('Titulo', 'Sin Título')} - {d_padre.get('Autor', '')} (Token: {registro['token_padre'][:10]}...)")
                        elif entidad_padre['tipo'] == 'CURADOR':
                            st.warning(f"✒️ **Curador Responsable:** {d_padre.get('Nombre', '')} (Token: {registro['token_padre'][:10]}...)")
                        elif entidad_padre['tipo'] == 'CONTRATO_AUREO':
                            st.info(f"🪙 **Contrato Áureo Origen:** {d_padre.get('Titulo', 'Obra Áurea')} (Token: {registro['token_padre'][:10]}...)")
                if registro['token_abuelo']:
                    entidad_abuelo = buscar_registro(registro['token_abuelo'])
                    if entidad_abuelo and entidad_abuelo['tipo'] == 'CURADOR':
                        d_abuelo = json.loads(entidad_abuelo['datos_json'])
                        st.warning(f"✒️ **Curador Responsable:** {d_abuelo.get('Nombre', '')} (Token: {registro['token_abuelo'][:10]}...)")
        else:
            st.error("Espejismo Informativo: El token o TASH no existe en el Ledger Invariante.")

# =========================================================================
# TAB 6: BIBLIOTECA (LECTURA DEL SUSTRATO TIPO KINDLE)
# =========================================================================
with tabs[5]:
    st.subheader("Biblioteca: Recomposición Trayectual (M0)")
    
    ledger_actual_t6 = cargar_ledger_completo()
    libros_disponibles = [x for x in ledger_actual_t6 if x["tipo"] == "LIBRO"]
    
    if libros_disponibles:
        opciones_libros = {}
        for lib in libros_disponibles:
            datos_lib = json.loads(lib["datos_json"])
            titulo = f"{datos_lib.get('Titulo', 'Sin Título')} ({datos_lib.get('Autor', 'Desconocido')}) - Token: {lib['token'][:10]}..."
            opciones_libros[titulo] = lib["token"]
            
        libro_seleccionado_titulo = st.selectbox("Seleccionar Obra Tokenizada:", options=list(opciones_libros.keys()))
        token_libro_sel = opciones_libros[libro_seleccionado_titulo]
        
        paginas_libro = [p for p in ledger_actual_t6 if p["tipo"] == "PAGINA" and p["token_padre"] == token_libro_sel]
        
        if paginas_libro:
            paginas_libro.sort(key=lambda x: int(json.loads(x["datos_json"]).get("NumeroPagina", 0)))
            
            sesion_pag_key = f"pagina_actual_{token_libro_sel}"
            if sesion_pag_key not in st.session_state:
                st.session_state[sesion_pag_key] = 0
                
            total_pags = len(paginas_libro)
            idx_actual = st.session_state[sesion_pag_key]
            
            if idx_actual >= total_pags:
                idx_actual = max(0, total_pags - 1)
                st.session_state[sesion_pag_key] = idx_actual
            
            col_izq, col_centro, col_der = st.columns([1, 2, 1])
            with col_izq:
                if st.button("⬅️ Página Anterior") and idx_actual > 0:
                    st.session_state[sesion_pag_key] -= 1
                    st.rerun()
            with col_centro:
                st.markdown(f"<div style='text-align: center; font-size: 1.2em; color: #f3c969;'>Página {idx_actual + 1} de {total_pags}</div>", unsafe_allow_html=True)
            with col_der:
                if st.button("Página Siguiente ➡️") and idx_actual < total_pags - 1:
                    st.session_state[sesion_pag_key] += 1
                    st.rerun()
                    
            st.markdown("---")
            
            pag_en_pantalla = paginas_libro[idx_actual]
            datos_pag = json.loads(pag_en_pantalla["datos_json"])
            texto_pag = datos_pag.get("Texto", "")
            num_o1 = datos_pag.get("NumeroPagina", "S/N")
            
            texto_sanitizado = html.escape(texto_pag).replace("\n", "<br>")
            
            st.markdown(f"#### Sustrato Literario: Serial O(1) #{num_o1}")
            st.markdown(
                f"""
                <div class='babilon-paper' style='border: 1.5px solid #c89636; border-radius: 12px; padding: 30px; background-color: #f4ebd7; color: #1b1610; font-size: 1.1em; line-height: 1.65; font-family: "Georgia", serif; min-height: 300px; box-shadow: inset 0 0 24px rgba(130, 96, 36, 0.15);'>
                    {texto_sanitizado}
                </div>
                """, 
                unsafe_allow_html=True
            )
            st.caption(f"Firma de Fase (ΔΦ): `{pag_en_pantalla['token']}` | Timestamp: `{pag_en_pantalla['timestamp']}`")
            
        else:
            st.info("Esta obra aún no contiene páginas procesadas bajo desentropía.")
    else:
        st.info("No hay sustratos literarios registrados en la biblioteca de Babilon.")

# =========================================================================
# TAB 7: TIME CONTRACT: ÁUREO (OBRA 1001 - TINTA SECA)
# =========================================================================
with tabs[6]:
    st.subheader("⏳ Time Contract: Áureo — Obra 1001 (Sustrato Dinámico 24!)")
    st.caption("Capa 4 sobre MonkeyBackendV3_2: M0 invariante con proyección trayectual Mn por microsegundo (Hora Guadalajara UTC-6).")

    subtabs_aureo = st.tabs([
        "1. Emitir Contrato Áureo (M0)",
        "2. Abrir Ficha / Leer Token (Mn / Espejismo)",
        "3. Reconstruir por Identificador de Permutación"
    ])

    ledger_actual_t7 = cargar_ledger_completo()
    lista_curadores_t7 = [x["token"] for x in ledger_actual_t7 if x["tipo"] == "CURADOR"]

    # --- SUBTAB 7.1: EMISIÓN DEL CONTRATO ÁUREO ---
    with subtabs_aureo[0]:
        st.markdown("#### Emisión y Sellado del Sustrato Áureo (24! Permutaciones)")
        modo_semilla = st.radio(
            "Configuración de Semilla Temporal (Guadalajara UTC-6):",
            options=[
                "Semilla Maestra Obra 1001 (2026-11-08 17:00:00 GDL)",
                "Semilla Dinámica (Fecha seleccionable + Hora exacta de emisión GDL)"
            ],
            horizontal=True
        )
        usar_default_sem = modo_semilla.startswith("Semilla Maestra")
        fecha_din = None
        if not usar_default_sem:
            fecha_din = st.date_input("Fecha Semilla Dinámica (Guadalajara):", value=datetime(2026, 11, 8).date())

        with st.form("form_emitir_aureo"):
            libros_dict_t7 = {}
            for x_lib in ledger_actual_t7:
                if x_lib["tipo"] == "LIBRO":
                    d_lib = json.loads(x_lib["datos_json"])
                    lbl_lib = f"{d_lib.get('Titulo', 'Sin Título')} - {d_lib.get('Autor', '')} ({x_lib['token'][:8]}...)"
                    libros_dict_t7[lbl_lib] = x_lib["token"]

            c_a1, c_a2 = st.columns(2)
            with c_a1:
                aur_curador = st.selectbox(
                    "Token del Curador (Opcional / Responsable):",
                    options=["(Sin Curador Vinculado)"] + lista_curadores_t7
                )
                aur_libro_lbl = st.selectbox(
                    "Token de Libro / Sustrato Base (Opcional — Obra en sí o parte de libro):",
                    options=["(Obra Independiente / Libro en sí mismo)"] + list(libros_dict_t7.keys())
                )
                aur_titulo = st.text_input("Título de la Obra Áurea:", value="Obra 1001: Reloj de Tinta Seca")
            with c_a2:
                aur_autor = st.text_input("Autor:", value="Jorge Torres Gómez")
                aur_serial = st.text_input("Serial / Ficha Catálogo:", value="1001")

            aur_versos_txt = st.text_area(
                "Sustrato Base M0 (24 versos/elementos, uno por línea):",
                value="\n".join(POEMA_AUREO_M0_DEFAULT),
                height=260
            )

            btn_emitir_aureo = st.form_submit_button("Sellar Contrato Áureo en el Ledger")
            if btn_emitir_aureo:
                versos_limpios = [v.strip() for v in aur_versos_txt.splitlines() if v.strip()]
                if len(versos_limpios) < 2:
                    st.error("El sustrato M0 requiere al menos 2 elementos para operar permutaciones.")
                else:
                    token_libro_vinculado = (
                        ""
                        if aur_libro_lbl == "(Obra Independiente / Libro en sí mismo)"
                        else libros_dict_t7.get(aur_libro_lbl, "")
                    )
                    token_curador_vinculado = "" if aur_curador == "(Sin Curador Vinculado)" else aur_curador

                    res_emision = backend.emitir_contrato_aureo(
                        titulo=aur_titulo,
                        autor=aur_autor,
                        m0_elementos=versos_limpios,
                        usar_semilla_default=usar_default_sem,
                        fecha_semilla_dinamica=fecha_din,
                        metadatos_extra={
                            "SerialCatalogo": aur_serial,
                            "TokenLibroBase": token_libro_vinculado or None,
                            "TokenCurador": token_curador_vinculado or None,
                        },
                    )
                    # Trazabilidad jerárquica máxima: si hay libro vinculado (Pestaña 2),
                    # el libro es token_padre y el curador es token_abuelo; si es obra en sí misma,
                    # el curador (si existe) actúa como token_padre.
                    if token_libro_vinculado:
                        padre_token = token_libro_vinculado
                        abuelo_token = token_curador_vinculado
                    else:
                        padre_token = token_curador_vinculado
                        abuelo_token = ""

                    # En datos_json del ledger público no exponemos en claro la clave temporal;
                    # queda cifrada dentro del TASH AES-256-GCM.
                    datos_publicos_ledger = {
                        "tipo_contrato": "TIME_CONTRACT_AUREO",
                        "Titulo": aur_titulo,
                        "Autor": aur_autor,
                        "SerialCatalogo": aur_serial,
                        "total_elementos": len(versos_limpios),
                        "zona_horaria": "America/Guadalajara (UTC-6)",
                        "es_semilla_default": usar_default_sem,
                        "TokenLibroBase": token_libro_vinculado or None,
                    }
                    insertar_registro(
                        tipo="CONTRATO_AUREO",
                        tash=res_emision["tash"],
                        token=res_emision["token"],
                        datos_json=json.dumps(datos_publicos_ledger, ensure_ascii=False),
                        timestamp_eli=res_emision["timestamp_eli"],
                        token_padre=padre_token,
                        token_abuelo=abuelo_token,
                        serial_o1=aur_serial,
                    )
                    st.success(f"✅ Contrato Áureo sellado. TOKEN: `{res_emision['token']}`")
                    st.warning(f"🔑 Clave Temporal de Emisión (Guárdela en privado, no se muestra en la ficha pública): `{res_emision['clave_temporal']}`")
                    st.rerun()

    # --- SUBTAB 7.2: APERTURA DE FICHA / LECTURA EN MICROSEGUNDO ---
    with subtabs_aureo[1]:
        st.markdown("#### Apertura de Ficha Tokenizada (Evaluación en Microsegundo)")
        contratos_aureos = [x for x in ledger_actual_t7 if x["tipo"] == "CONTRATO_AUREO"]

        if contratos_aureos:
            opciones_aur = {}
            for c_aur in contratos_aureos:
                d_aur = json.loads(c_aur["datos_json"])
                lbl = f"Ficha #{d_aur.get('SerialCatalogo', '1001')} — {d_aur.get('Titulo', 'Obra 1001')} ({c_aur['token'][:10]}...)"
                opciones_aur[lbl] = c_aur

            sel_lbl = st.selectbox("Seleccionar Ficha / Moneda Áurea:", options=list(opciones_aur.keys()))
            contrato_sel = opciones_aur[sel_lbl]

            # Representación visual estática de ficha/moneda antes de abrir (arena + dorado + turquesa)
            st.markdown(
                f"""
                <div style="border: 1.5px solid #e3b857; border-radius: 12px; padding: 18px; background: linear-gradient(135deg, #1b1610 0%, #0d2325 100%); color: #f5e6c4; margin-bottom: 16px;">
                    <div style="font-size: 0.85em; color: #22c1b3; letter-spacing: 1px; font-weight: 700;">🪙 FICHA DE CONTRATO TEMPORAL ÁUREO • SERAPEUM</div>
                    <div style="font-size: 1.25em; font-weight: bold; margin-top: 4px; color: #f5cf76;">{json.loads(contrato_sel['datos_json']).get('Titulo', 'Obra 1001')}</div>
                    <div style="font-size: 0.85em; opacity: 0.9; margin-top: 4px; color: #d7c59d;">Token: <code>{contrato_sel['token']}</code></div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            clave_lectura_in = st.text_input(
                "Clave Temporal (Fecha y Hora Semilla GDL, ej. 2026-11-08 17:00:00) — Dejar vacío para abrir ficha pública:",
                type="password",
                key="clave_apertura_aureo"
            )

            if st.button("🔓 Abrir Ficha en este Microsegundo", key="btn_abrir_ficha_aureo"):
                resultado_lectura = backend.abrir_contrato_aureo(
                    tash=contrato_sel["tash"],
                    token=contrato_sel["token"],
                    clave_usuario=clave_lectura_in,
                )
                st.session_state["ultima_lectura_aureo"] = resultado_lectura
                st.session_state["contrato_origen_lectura"] = contrato_sel["token"]

            lectura_act = st.session_state.get("ultima_lectura_aureo")
            if lectura_act and st.session_state.get("contrato_origen_lectura") == contrato_sel["token"]:
                if lectura_act.get("ok"):
                    poema_render = "<br>".join(html.escape(v) for v in lectura_act["elementos_proyectados"])
                    st.markdown(
                        f"""
                        <div style="border: 1.5px solid #c89636; border-radius: 12px; padding: 28px; background-color: #18140f; color: #f3e6ca; font-family: 'JetBrains Mono', monospace; line-height: 2.0;">
                            {poema_render}
                            <hr style="border-color: #5e4921;">
                            <div style="text-align: right; font-size: 0.85em; color: #22c1b3;">
                                Instante de Lectura: {lectura_act['instante_lectura_gdl']}<br>
                                Identificador de Permutación: <strong>{lectura_act['id_permutacion']}</strong><br>
                                Timestamp Soberano: {lectura_act['timestamp_eli_lectura']}
                            </div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

                    st.markdown("##### Guardar Lectura / Variación en el Ledger")
                    etiqueta_guardado = st.text_input(
                        "Etiqueta o nota de archivo para esta variación / espejismo:",
                        value=f"Permutación #{lectura_act['id_permutacion']}",
                        key="nota_guardado_aureo"
                    )
                    if st.button("💾 Guardar Token de esta Permutación en el Ledger", key="btn_guardar_variacion_aureo"):
                        payload_var = json.dumps(
                            {
                                "tipo_registro": "VARIACION_AUREA",
                                "Etiqueta": etiqueta_guardado,
                                "id_permutacion": str(lectura_act["id_permutacion"]),
                                "fase_reconstruccion": lectura_act["fase_reconstruccion"],
                                "instante_lectura_gdl": lectura_act["instante_lectura_gdl"],
                                "elementos": lectura_act["elementos_proyectados"],
                            },
                            ensure_ascii=False,
                        )
                        res_v = backend.emitir(payload_var)
                        tash_v = f"{res_v[0]}|TICK_FIRMA:{res_v[5]}"
                        token_v = res_v[1]
                        insertar_registro(
                            tipo="VARIACION_AUREA",
                            tash=tash_v,
                            token=token_v,
                            datos_json=payload_var,
                            timestamp_eli=res_v[4],
                            token_padre=contrato_sel["token"],
                            serial_o1=str(lectura_act["id_permutacion"]),
                        )
                        st.success(f"✅ Variación guardada en el Ledger. TOKEN: `{token_v}`")
                        st.rerun()
                else:
                    st.error(f"Error al abrir ficha: {lectura_act.get('error')}")
        else:
            st.info("Aún no hay contratos áureos emitidos. Crea el primero en la subpestaña '1. Emitir Contrato Áureo (M0)'.")

    # --- SUBTAB 7.3: RECONSTRUCCIÓN POR IDENTIFICADOR DE PERMUTACIÓN ---
    with subtabs_aureo[2]:
        st.markdown("#### Reconstrucción Trayectual por Identificador de Permutación")
        st.caption("Introduce el número/identificador de permutación para recomponer la disposición exacta desde M0.")

        contratos_rec = [x for x in ledger_actual_t7 if x["tipo"] == "CONTRATO_AUREO"]
        if contratos_rec:
            opciones_rec = {}
            for c_r in contratos_rec:
                d_r = json.loads(c_r["datos_json"])
                lbl_r = f"Ficha #{d_r.get('SerialCatalogo', '1001')} — {d_r.get('Titulo', 'Obra 1001')} ({c_r['token'][:10]}...)"
                opciones_rec[lbl_r] = c_r

            sel_rec_lbl = st.selectbox("Sustrato Base (M0) de Referencia:", options=list(opciones_rec.keys()), key="sel_rec_m0")
            contrato_rec = opciones_rec[sel_rec_lbl]

            id_perm_buscar = st.text_input("Identificador de Permutación (Número):", key="id_perm_rec_input")
            clave_rec_opcional = st.text_input(
                "Clave Temporal (Opcional — solo si se reconstruye una lectura con clave conocida):",
                type="password",
                key="clave_rec_opcional"
            )

            if st.button("🔍 Reconstruir Disposición", key="btn_reconstruir_perm"):
                if id_perm_buscar.strip().isdigit():
                    ok_d, msg_d, datos_c = backend.verificar_y_descifrar(contrato_rec["tash"], contrato_rec["token"])
                    if ok_d and datos_c:
                        m0_lista = datos_c.get("M0", [])
                        clave_real_c = datos_c.get("clave_temporal", "")
                        clave_ing = clave_rec_opcional.strip()

                        if clave_ing and hmac.compare_digest(clave_ing, clave_real_c):
                            fase_rec = f"SINCERIDAD|{clave_real_c}|{contrato_rec['token'][:16]}"
                        else:
                            fase_rec = "ESPEJISMO_PUBLICO"

                        versos_rec = backend.reconstruir_por_id(
                            m0_elementos=m0_lista,
                            id_permutacion=int(id_perm_buscar.strip()),
                            fase_reconstruccion=fase_rec,
                        )
                        poema_rec_html = "<br>".join(html.escape(v) for v in versos_rec)
                        st.markdown(
                            f"""
                            <div style="border: 1.5px solid #e3b857; border-radius: 12px; padding: 28px; background-color: #18140f; color: #f3e6ca; font-family: 'JetBrains Mono', monospace; line-height: 2.0;">
                                {poema_rec_html}
                                <hr style="border-color: #5e4921;">
                                <div style="text-align: right; font-size: 0.85em; color: #22c1b3;">
                                    Disposición Reconstruida • Identificador #{id_perm_buscar.strip()}
                                </div>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )
                    else:
                        st.error(f"No se pudo verificar el sustrato M0: {msg_d}")
                else:
                    st.warning("Ingresa un número entero válido de identificador de permutación.")
        else:
            st.info("No hay contratos áureos registrados en el ledger para reconstruir.")
