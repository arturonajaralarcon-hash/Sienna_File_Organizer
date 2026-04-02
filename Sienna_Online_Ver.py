import streamlit as st
import io
import zipfile
import os
import json

# ==========================================
# 1. CONFIGURACIÓN VISUAL
# ==========================================
st.set_page_config(page_title="SIENNA | Online Version", page_icon="▪️", layout="wide")

st.markdown("""
<style>
    /* TIPOGRAFÍA TÉCNICA */
    p, h1, h2, h3, h4, h5, h6, div, span, label, button, input, textarea, li {
        font-family: 'Consolas', 'Courier New', monospace;
    }

    /* VARIABLES DE COLOR (ADAPTATIVO) */
    :root {
        --fondo-app: #EAEAEA;
        --texto-app: #333333;
        --fondo-input: #FFFFFF;
        --borde: #333333;
    }
    @media (prefers-color-scheme: dark) {
        :root {
            --fondo-app: #333333;
            --texto-app: #EAEAEA;
            --fondo-input: #444444;
            --borde: #EAEAEA;
        }
    }

    /* ESTILOS GENERALES */
    .stApp { background-color: var(--fondo-app); color: var(--texto-app); }
    p, h1, h2, h3, h4, label, li, .stMarkdown { color: var(--texto-app) !important; }

    /* BOTONES */
    button, div.stButton > button, div.stDownloadButton > button, [data-testid="stFileUploader"] button {
        background-color: transparent !important;
        color: var(--texto-app) !important;
        border: 2px dashed var(--borde) !important;
        border-radius: 8px !important;
        transition: all 0.3s ease;
        text-transform: uppercase;
        font-weight: bold;
    }
    button:hover, div.stButton > button:hover, div.stDownloadButton > button:hover, [data-testid="stFileUploader"] button:hover {
        background-color: var(--borde) !important;
        color: var(--fondo-app) !important;
        border-style: solid !important;
    }

    /* INPUTS */
    .stTextInput > div > div, div[data-baseweb="select"] > div, .stTextArea > div > div {
        background-color: var(--fondo-input) !important;
        border: 1px solid var(--borde) !important;
        color: var(--texto-app) !important;
    }
    .stTextInput input, .stTextArea textarea { color: var(--texto-app) !important; }
    
    /* DROPDOWNS */
    div[data-baseweb="popover"], div[data-baseweb="menu"] {
        background-color: var(--fondo-input) !important;
        border: 1px solid var(--borde) !important;
    }
    div[data-baseweb="option"], li[data-baseweb="option"] { color: var(--texto-app) !important; }

    /* FILE UPLOADER */
    [data-testid="stFileUploader"] {
        background-color: var(--fondo-input) !important;
        border: 1px dashed var(--borde) !important;
    }
    [data-testid="stFileUploaderDropzone"] div, [data-testid="stFileUploaderDropzone"] span, [data-testid="stFileUploaderDropzone"] small {
        color: var(--texto-app) !important;
    }

    /* EXPANDER */
    .streamlit-expanderHeader {
        background-color: var(--fondo-input) !important;
        color: var(--texto-app) !important;
        border: 1px dashed var(--borde) !important;
    }
    .streamlit-expanderContent {
        border: 1px dashed var(--borde) !important;
        border-top: none;
        color: var(--texto-app) !important;
    }
    .streamlit-expanderHeader svg { fill: var(--texto-app) !important; }
    
    /* BARRA PROGRESO */
    .stProgress > div > div > div > div { background-color: var(--texto-app) !important; }
    
    hr { border-top: 1px solid var(--borde) !important; }
    #MainMenu {visibility: hidden;} footer {visibility: hidden;} header {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

# ==========================================
# 2. LÓGICA DE DATOS (MASTER LIST FUSIONADA)
# ==========================================
if "maestro_carpetas" not in st.session_state:
    st.session_state.maestro_carpetas = {
        "Anteproyecto": [
            "AP-00_Memoria_Descriptiva.docx",
            "AP-01_Planta_Baja_Estado_Actual.dwg",
            "AP-02_Planta_Alta_Estado_Actual.dwg",
            "AP-03_Levantamiento_Fotografico.dwg",
            "AP-08_Plantas_de_Intervencion.dwg",
            "00_Bocetos/Sketchup/Modelo_3D_ARQ.skp",
            "00_Bocetos/Sketchup/Proceso.skp",
            "00_Bocetos/Rhino/Modelo_Parametrico.3dm",
            "00_Bocetos/Diagramas_de_proceso",
            "01_Maquetas/Maqueta_de_Estudio_Fotos",
            "01_Maquetas/Maqueta_de_Estudio_Editables",
            "01_Maquetas/Maqueta_Final",
            "01_Maquetas/Maqueta_Virtual_RVT.rvt", 
            "02_Presentacion/Lamina_Base.indd"
        ],
        "Arquitectonico": [
            "01_Proyecto_OBRA_NUEVA/01_Arquitectonico/ARQ-01_Plantas.dwg",
            "01_Proyecto_OBRA_NUEVA/01_Arquitectonico/ARQ-02_Cortes.dwg",
            "01_Proyecto_OBRA_NUEVA/01_Arquitectonico/ARQ-03_Fachadas.dwg",
            "01_Proyecto_OBRA_NUEVA/02_Ejes_y_Trazo/TRA-01_Trazo.dwg",
            "01_Proyecto_OBRA_NUEVA/03_Albañilerias/ALB-01_Albañileria.dwg",
            "01_Proyecto_OBRA_NUEVA/04_Carpinterias/CAR-01_Carpinteria.dwg",
            "01_Proyecto_OBRA_NUEVA/05_Herrerias/HER-01_Herreria.dwg",
            "01_Proyecto_OBRA_NUEVA/06_Cancelerias/CAR-01_Canceleria.dwg",
            "02_Proyecto_REHABILITACION",
            "03_Obra_Exterior/OE-01_Exterior.dwg"
        ],
        "Estructural": [
            "EST_01_Cortes_por_Fachada/EST-01.dwg",
            "EST_02_Planta_de_Cimentacion/EST-02_Cimentacion.dwg",
            "EST_03_Estructura/EST-04_Estructura.dwg",
            "EST_03_Estructura/Modelo_Analitico.rvt",
            "EST_04_Losas/EST-05_Losas.dwg"
        ],
        "Electrico": [
            "ELE-01_Plantas.dwg",
            "ELE-02_Cuadro_Cargas.dwg"
        ],
        "Hidrosanitario": [
            "IH-01_Instalaciones_Hidraulicas.dwg",
            "ISP-01_Sanitarias_Pluviales.dwg"
        ],
        "Voz y Datos": [
            "VYD-01_Instalacion.dwg"
        ],
        "HVAC": [
            "HVAC-01_Aire_Acondicionado.dwg",
            "HVAC-02_Extraccion_y_Ventilacion.dwg",
            "HVAC-03_Equipos_y_Fichas.xlsx"
        ],
        "Costos": [
            "01_Fichas_Tecnicas",
            "02_Generadores/Generadores_Base.xlsx"
        ],
        "Ambiental": [
            "AMB-01_Inventario_Vegetacion.dwg",
            "AMB-02_Impacto_Ambiental.docx"
        ],
        "Renders": [
            "01_Historial",
            "02_Finales"
        ]
    }
orden_original = list(st.session_state.maestro_carpetas.keys())

# ==========================================
# 3. INTERFAZ PRINCIPAL
# ==========================================
st.title("SIENNA File Organizer | Online Version")
st.markdown("**Generador de árbol de carpetas para comenzar proyecto.**")
st.caption("INFRAESTRUCTURA DIGITAL")

st.markdown("---")

col1, col2 = st.columns(2)
with col1: ciudad = st.text_input("UBICACION [CIUDAD]", "Escribe la ciudad, localidad...")
with col2: proyecto = st.text_input("NOMBRE DEL PROYECTO", "Escribe el nombre del proyecto...")

st.markdown("---")

st.markdown("**PLANTILLAS BASE [ SUBE TUS ARCHIVOS EN BLANCO PRECONFIGURADOS. EJEMPLO: UN DWG CON LAYERS, CALIDAD DE LÍNEA, BLOQUES... ]**")

# --- FILA 1: CAD / BIM / 3D ---
c1, c2, c3 = st.columns(3)
with c1: plantilla_dwg = st.file_uploader("AUTOCAD (.DWG)", type=["dwg"])
with c2: plantilla_rvt = st.file_uploader("REVIT (.RVT / .RTE)", type=["rvt", "rte"])
with c3: plantilla_skp = st.file_uploader("SKETCHUP (.SKP)", type=["skp"])

# --- FILA 2: RHINO / DATA / DOCS ---
c4, c5, c6 = st.columns(3)
with c4: plantilla_3dm = st.file_uploader("RHINO (.3DM)", type=["3dm"])
with c5: plantilla_xlsx = st.file_uploader("EXCEL (.XLSX)", type=["xlsx"])
with c6: plantilla_docx = st.file_uploader("WORD (.DOCX)", type=["docx"])

st.markdown("---")

st.markdown("**PARTIDAS ACTIVAS [ SE GENERARÁ UNA CARPETA CON CADA UNA DE LAS PARTIDAS MOSTRADAS: ]**")
seleccion = st.multiselect("Disciplinas:", options=orden_original, default=orden_original, label_visibility="collapsed")

st.markdown("---")

# ==========================================
# 4. MOTOR DE GENERACIÓN
# ==========================================
estructura_final = []
lista_para_batch = [] 
base_path = f"01_Proyectos/{ciudad}/{proyecto}"

# 1. Base
estructura_final.extend([
    f"{base_path}/00_Insumos/00_Cotizacion",
    f"{base_path}/01_Xref/XRef_ARQ.dwg",
    f"{base_path}/01_Xref/XRef_EST.dwg"
])

# 2. Ejecutivo + Entrega
contador = 1
for disciplina in orden_original:
    if disciplina in seleccion:
        nombre_carpeta = f"PROY-{contador:02d}_{disciplina}"
        ruta_ejecutivo = f"{base_path}/03_Proyecto_EJECUTIVO/{nombre_carpeta}"
        ruta_entrega_base = f"{base_path}/04_Proyecto_Ejecutivo_ENTREGA/{nombre_carpeta}"
        
        estructura_final.append(ruta_ejecutivo)
        estructura_final.append(f"{ruta_entrega_base}/01_PDF")
        estructura_final.append(f"{ruta_entrega_base}/02_Editables")

        for it in st.session_state.maestro_carpetas[disciplina]:
            ruta_archivo = f"{ruta_ejecutivo}/{it}"
            estructura_final.append(ruta_archivo)
            
            # Vínculo para el .BAT (Solo archivos)
            if "." in os.path.basename(it):
                # FIX: Reemplazo de diagonales fuera del f-string
                path_norm = it.replace('/', '\\')
                src = f"03_Proyecto_EJECUTIVO\\{nombre_carpeta}\\{path_norm}"
                dst = f"04_Proyecto_Ejecutivo_ENTREGA\\{nombre_carpeta}\\02_Editables\\{os.path.basename(it)}.lnk"
                lista_para_batch.append((src, dst))
        contador += 1

# 3. Función BAT
def generar_bat(lista):
    contenido = "@echo off\nchcp 65001 >nul\necho SIENNA | VINCULADOR\necho Vinculando archivos...\n"
    for src, dst in lista:
        cmd = f'powershell "$s=(New-Object -COM WScript.Shell).CreateShortcut(\'%CD%\\{dst}\'); $s.TargetPath=\'%CD%\\{src}\'; $s.Save()"'
        contenido += f'echo Enlazando: {os.path.basename(src)}\n{cmd}\n'
    contenido += "\necho PROCESO TERMINADO.\npause\n"
    return contenido

# ==========================================
# 5. EJECUCIÓN
# ==========================================
if st.button(f"EJECUTAR SISTEMA [ {len(estructura_final)} ELEMENTOS ]"):
    
    progreso = st.progress(0, text="INICIANDO SIENNA...")
    buffer = io.BytesIO()
    
    # Lectura de bytes
    b_dwg = plantilla_dwg.getvalue() if plantilla_dwg else b""
    b_rvt = plantilla_rvt.getvalue() if plantilla_rvt else b""
    b_skp = plantilla_skp.getvalue() if plantilla_skp else b""
    b_3dm = plantilla_3dm.getvalue() if plantilla_3dm else b""
    b_xlsx = plantilla_xlsx.getvalue() if plantilla_xlsx else b""
    b_docx = plantilla_docx.getvalue() if plantilla_docx else b""
    
    with zipfile.ZipFile(buffer, "a", zipfile.ZIP_DEFLATED, False) as zf:
        total = len(estructura_final)
        for i, ruta in enumerate(estructura_final):
            # Barra de progreso
            progreso.progress(int(((i+1)/total)*100), text=f"CREANDO: {os.path.basename(ruta)}")
            
            ext = os.path.splitext(ruta)[1].lower()
            if ext:
                data = b""
                # Inyección de Plantillas
                if ext == ".dwg" and b_dwg: data = b_dwg
                elif ext in [".rvt", ".rte"] and b_rvt: data = b_rvt
                elif ext == ".skp" and b_skp: data = b_skp
                elif ext == ".3dm" and b_3dm: data = b_3dm
                elif ext == ".xlsx" and b_xlsx: data = b_xlsx
                elif ext == ".docx" and b_docx: data = b_docx
                
                zf.writestr(ruta, data)
            else:
                if not ruta.endswith("/"): ruta += "/"
                zf.writestr(ruta, "")
        
        # Script .bat
        zf.writestr(f"{base_path}/VINCULAR_ENTREGA.bat", generar_bat(lista_para_batch))

    progreso.progress(100, text="¡COMPLETADO!")
    st.success("SISTEMA GENERADO.")
    st.download_button("DESCARGAR ZIP", buffer.getvalue(), f"{ciudad}_{proyecto}.zip", "application/zip")

# ==========================================
# 6. CONFIGURACIÓN
# ==========================================
st.markdown("<br><br>", unsafe_allow_html=True)
with st.expander("CONFIGURACION DEL MASTER"):
    tab_edit, tab_add = st.tabs(["EDITAR ESTRUCTURA", "AGREGAR DISCIPLINA"])
    
    with tab_edit:
        c1, c2 = st.columns([1,2])
        with c1: op = st.selectbox("DISCIPLINA:", orden_original)
        with c2:
            txt = json.dumps(st.session_state.maestro_carpetas[op], indent=4, ensure_ascii=False)
            new_txt = st.text_area("JSON:", value=txt, height=300)
            if st.button("GUARDAR"):
                try:
                    st.session_state.maestro_carpetas[op] = json.loads(new_txt)
                    st.success("OK")
                    st.rerun()
                except: st.error("ERROR JSON")
    
    with tab_add:
        new_name = st.text_input("NOMBRE:")
        if st.button("CREAR"):
            if new_name:
                st.session_state.maestro_carpetas[new_name] = []
                st.rerun()
