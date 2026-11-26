import streamlit as st
import pandas as pd
import plotly.express as px
import random

# ==========================================
# 1. CONFIGURACIÓN GENERAL
# ==========================================

st.set_page_config(
    page_title="Dashboard de Estudiantes",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

RUTA = "Database/Estudiantes_Matriculados_en_Programas_Académicos_-_Institución_Universitaria_Colegio_Mayor_de_Antioquia_20261126.csv"

# Paleta institucional
COLORES = {
    "principal": "#CB7087",
    "secundario": "#EDBECA",
    "terciario": "#FFD6DC",
    "fondo": "#FFF1E4"
}

PALETA = [
    "#CB7087",
    "#EDBECA",
    "#FFD6DC",
    "#CB7087"
]

COLUMNAS_FILTRO = {
    "Tipo de inscripción": "TIPO INSCRIPCION",
    "Programa": "PROGRAMA",
    "Sexo biológico": "SEXO BIOLOGICO"
}

# ==========================================
# 2. ESTILOS CSS
# ==========================================

st.markdown("""
<style>

/* Fondo general */
.stApp {
    background-color: #FFF1E4;
}

/* Contenedor principal */
.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

/* Títulos */
h1, h2, h3 {
    color: #663847 !important;
    font-weight: 700 !important;
}

/* Texto */
p, label, span {
    color: #59434A;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background-color: #FFD6DC;
}

/* Métricas */
div[data-testid="stMetric"] {
    background-color: white;
    padding: 22px;
    border-radius: 16px;
    border-left: 5px solid #CB7087;
    box-shadow: 0 4px 15px rgba(203,112,135,0.10);
}

/* Valor de métricas */
div[data-testid="stMetricValue"] {
    color: #CB7087;
    font-weight: 800;
}

/* Etiquetas de métricas */
div[data-testid="stMetricLabel"] {
    color: #75515D;
}

/* Pestañas */
.stTabs [data-baseweb="tab-list"] {
    gap: 12px;
    background-color: #FFD6DC;
    padding: 10px;
    border-radius: 12px;
}

.stTabs [data-baseweb="tab"] {
    background-color: #FFF1E4;
    border-radius: 10px;
    color: #663847;
    padding: 10px 20px;
    font-weight: 600;
}

.stTabs [aria-selected="true"] {
    background-color: #CB7087 !important;
    color: white !important;
}

/* Botones */
.stDownloadButton button {
    background-color: #CB7087;
    color: white;
    border: none;
    border-radius: 10px;
    font-weight: 600;
}

.stDownloadButton button:hover {
    background-color: #A9536D;
    color: white;
}

/* Selectores */
div[data-baseweb="select"] {
    border-radius: 10px;
}

/* Separadores */
hr {
    border-color: #EDBECA;
}

/* Descripciones */
.descripcion {
    background-color: white;
    border-left: 4px solid #CB7087;
    padding: 15px 20px;
    border-radius: 10px;
    margin: 10px 0 25px 0;
    color: #75515D;
    font-size: 14px;
    box-shadow: 0 3px 12px rgba(203,112,135,0.08);
}

/* Encabezado */
.encabezado {
    background: linear-gradient(
        110deg,
        #CB7087,
        #EDBECA
    );
    padding: 30px;
    border-radius: 18px;
    margin-bottom: 25px;
}

.encabezado h1 {
    color: white !important;
    margin-bottom: 8px;
}

.encabezado p {
    color: white !important;
    font-size: 15px;
    margin-bottom: 0;
}

</style>
""", unsafe_allow_html=True)

# ==========================================
# 3. CARGA DE DATOS
# ==========================================

@st.cache_data
def cargar_datos(ruta):
    datos = pd.read_csv(ruta)
    datos.columns = datos.columns.str.strip()
    return datos

try:
    df = cargar_datos(RUTA)
except Exception as e:
    st.error(f"Error al cargar la base de datos: {e}")
    st.stop()

# Validar columnas
columnas_faltantes = [
    columna
    for columna in COLUMNAS_FILTRO.values()
    if columna not in df.columns
]

if columnas_faltantes:
    st.error(
        f"Faltan estas columnas en el archivo: {columnas_faltantes}"
    )
    st.stop()

# ==========================================
# 4. ENCABEZADO
# ==========================================

st.markdown("""
<div class="encabezado">
    <h1>🎓 Dashboard de estudiantes matriculados</h1>
    <p>
        Panel de análisis estadístico y visualización
        de estudiantes de la Institución Universitaria
        Colegio Mayor de Antioquia.
    </p>
</div>
""", unsafe_allow_html=True)

# ==========================================
# 5. FILTROS INTERRELACIONADOS
# ==========================================

st.sidebar.markdown("## 🔎 Panel de filtros")
st.sidebar.caption("Personaliza la información que deseas analizar.")

filtros = {}

for nombre, columna in COLUMNAS_FILTRO.items():

    df_opciones = df.copy()

    for otro_nombre, otra_columna in COLUMNAS_FILTRO.items():

        if otro_nombre != nombre and filtros.get(otro_nombre):

            df_opciones = df_opciones[
                df_opciones[otra_columna].isin(
                    filtros[otro_nombre]
                )
            ]

    opciones = sorted(
        df_opciones[columna]
        .dropna()
        .unique()
        .tolist(),
        key=str
    )

    seleccion = st.sidebar.multiselect(
        nombre,
        options=opciones,
        default=[],
        key=f"filtro_{nombre}"
    )

    filtros[nombre] = seleccion

if st.sidebar.button("🔄 Limpiar filtros", use_container_width=True):
    for nombre in COLUMNAS_FILTRO:
        st.session_state[f"filtro_{nombre}"] = []
    st.rerun()

# ==========================================
# 6. APLICAR FILTROS
# ==========================================

df_filtrado = df.copy()

for nombre, columna in COLUMNAS_FILTRO.items():

    seleccion = filtros[nombre]

    if seleccion:
        df_filtrado = df_filtrado[
            df_filtrado[columna].isin(seleccion)
        ]

# ==========================================
# 7. INDICADORES PRINCIPALES
# ==========================================

st.markdown("## 📊 Resumen general")
st.caption("Indicadores generales según los filtros seleccionados.")

total = len(df_filtrado)

programas = df_filtrado["PROGRAMA"].nunique()

tipos = df_filtrado["TIPO INSCRIPCION"].nunique()

sexos = df_filtrado["SEXO BIOLOGICO"].nunique()

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "👥 Total estudiantes",
    f"{total:,}"
)

col2.metric(
    "📚 Programas",
    f"{programas:,}"
)

col3.metric(
    "📝 Tipos de inscripción",
    f"{tipos:,}"
)

col4.metric(
    "⚖️ Categorías de sexo",
    f"{sexos:,}"
)

st.divider()

# ==========================================
# 8. TEXTOS ALEATORIOS POR CATEGORÍA
# ==========================================

DESCRIPCIONES = {

    "Tipo de inscripción": [
        "Conoce cómo se distribuyen los estudiantes según su modalidad de ingreso a la institución.",
        "Explora las diferentes formas de vinculación académica de los estudiantes.",
        "Analiza las características de inscripción de la comunidad estudiantil.",
        "Descubre cuáles son los tipos de inscripción con mayor participación."
    ],

    "Programa": [
        "Descubre cuáles son los programas académicos con mayor número de estudiantes matriculados.",
        "Explora la distribución de estudiantes entre las diferentes áreas de formación.",
        "Conoce las preferencias académicas de la comunidad estudiantil.",
        "Identifica los programas que concentran la mayor participación estudiantil."
    ],

    "Sexo biológico": [
        "Analiza la composición de la población estudiantil según el sexo biológico registrado.",
        "Explora la distribución de los estudiantes por sexo biológico.",
        "Conoce cómo se encuentra conformada la población estudiantil.",
        "Observa la participación de cada categoría en la matrícula institucional."
    ]
}

# ==========================================
# 9. FUNCIÓN PARA CREAR GRÁFICOS
# ==========================================

def crear_grafico(datos, columna, titulo, tipo="bar"):

    resumen = (
        datos[columna]
        .fillna("Sin información")
        .astype(str)
        .value_counts()
        .reset_index()
    )

    resumen.columns = [columna, "Cantidad"]

    resumen = resumen.sort_values(
        "Cantidad",
        ascending=True
    )

    resumen["Porcentaje"] = (
        resumen["Cantidad"] / resumen["Cantidad"].sum() * 100
    )

    if tipo == "pie":

        fig = px.pie(
            resumen,
            names=columna,
            values="Cantidad",
            hole=0.58,
            color_discrete_sequence=PALETA
        )

        fig.update_traces(
            textinfo="percent",
            textposition="inside",
            hovertemplate=(
                "<b>%{label}</b><br>"
                "Estudiantes: %{value:,}<br>"
                "Participación: %{percent}"
                "<extra></extra>"
            )
        )

    else:

        fig = px.bar(
            resumen,
            x="Cantidad",
            y=columna,
            orientation="h",
            color="Cantidad",
            color_continuous_scale=[
                "#FFD6DC",
                "#EDBECA",
                "#CB7087"
            ],
            text="Cantidad",
            custom_data=["Porcentaje"]
        )

        fig.update_traces(
            textposition="outside",
            texttemplate="%{x:,.0f}",
            marker_line_width=0,
            hovertemplate=(
                "<b>%{y}</b><br>"
                "Estudiantes: %{x:,}<br>"
                "Participación: %{customdata[0]:.1f}%"
                "<extra></extra>"
            )
        )

        fig.update_coloraxes(showscale=False)

    fig.update_layout(
        title=dict(
            text=titulo,
            font=dict(
                size=18,
                color="#663847"
            )
        ),
        template="plotly_white",
        paper_bgcolor="rgba(255,255,255,0)",
        plot_bgcolor="rgba(255,255,255,0)",
        font=dict(
            family="Arial",
            color="#75515D",
            size=12
        ),
        showlegend=(tipo == "pie"),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=-0.25,
            xanchor="center",
            x=0.5
        ),
        margin=dict(
            l=15,
            r=35,
            t=65,
            b=30
        ),
        height=440,
        hoverlabel=dict(
            bgcolor="#FFF1E4",
            font_size=13,
            font_color="#663847"
        )
    )

    if tipo != "pie":
        fig.update_xaxes(
            title="Cantidad de estudiantes",
            showgrid=True,
            gridcolor="#F5E4E7",
            zeroline=False
        )

        fig.update_yaxes(
            title="",
            showgrid=False,
            automargin=True
        )

    return fig

# ==========================================
# 10. PESTAÑAS POR CATEGORÍA
# ==========================================

st.markdown("## 📈 Análisis por categorías")

st.caption(
    "Selecciona una categoría para explorar su comportamiento estadístico."
)

tab1, tab2, tab3 = st.tabs([
    "📝 Tipo de inscripción",
    "📚 Programa académico",
    "⚖️ Sexo biológico"
])

# ------------------------------------------
# PESTAÑA 1: TIPO DE INSCRIPCIÓN
# ------------------------------------------

with tab1:

    st.markdown("### Tipo de inscripción")

    st.markdown(
        f'<div class="descripcion">'
        f'{random.choice(DESCRIPCIONES["Tipo de inscripción"])}'
        f'</div>',
        unsafe_allow_html=True
    )

    if not df_filtrado.empty:

        col1, col2 = st.columns([1.5, 1])

        with col1:
            st.plotly_chart(
                crear_grafico(
                    df_filtrado,
                    "TIPO INSCRIPCION",
                    "Estudiantes por tipo de inscripción"
                ),
                use_container_width=True
            )

        with col2:
            st.plotly_chart(
                crear_grafico(
                    df_filtrado,
                    "TIPO INSCRIPCION",
                    "Participación porcentual",
                    tipo="pie"
                ),
                use_container_width=True
            )
    else:
        st.info("No existen datos para los filtros seleccionados.")

# ------------------------------------------
# PESTAÑA 2: PROGRAMA ACADÉMICO
# ------------------------------------------

with tab2:

    st.markdown("### Programa académico")

    st.markdown(
        f'<div class="descripcion">'
        f'{random.choice(DESCRIPCIONES["Programa"])}'
        f'</div>',
        unsafe_allow_html=True
    )

    if not df_filtrado.empty:

        st.plotly_chart(
            crear_grafico(
                df_filtrado,
                "PROGRAMA",
                "Distribución de estudiantes por programa"
            ),
            use_container_width=True
        )

        st.plotly_chart(
            crear_grafico(
                df_filtrado,
                "PROGRAMA",
                "Participación de los programas",
                tipo="pie"
            ),
            use_container_width=True
        )
    else:
        st.info("No existen datos para los filtros seleccionados.")

# ------------------------------------------
# PESTAÑA 3: SEXO BIOLÓGICO
# ------------------------------------------

with tab3:

    st.markdown("### Sexo biológico")

    st.markdown(
        f'<div class="descripcion">'
        f'{random.choice(DESCRIPCIONES["Sexo biológico"])}'
        f'</div>',
        unsafe_allow_html=True
    )

    if not df_filtrado.empty:

        col1, col2 = st.columns([1, 1])

        with col1:
            st.plotly_chart(
                crear_grafico(
                    df_filtrado,
                    "SEXO BIOLOGICO",
                    "Distribución por sexo biológico"
                ),
                use_container_width=True
            )

        with col2:
            st.plotly_chart(
                crear_grafico(
                    df_filtrado,
                    "SEXO BIOLOGICO",
                    "Participación porcentual",
                    tipo="pie"
                ),
                use_container_width=True
            )
    else:
        st.info("No existen datos para los filtros seleccionados.")

# ==========================================
# 11. TABLA DE DATOS
# ==========================================

st.divider()

with st.expander("📋 Consultar registros de estudiantes"):

    st.markdown("### Base de datos filtrada")

    st.caption(
        f"Total de registros encontrados: {len(df_filtrado):,}"
    )

    st.dataframe(
        df_filtrado,
        use_container_width=True,
        hide_index=True
    )

    csv = df_filtrado.to_csv(
        index=False
    ).encode("utf-8-sig")

    st.download_button(
        label="📥 Descargar datos filtrados",
        data=csv,
        file_name="estudiantes_filtrados.csv",
        mime="text/csv"
    )

# ==========================================
# 12. PIE DE PÁGINA
# ==========================================

st.divider()

st.markdown(
    """
    <div style="
        text-align:center;
        padding:15px;
        color:#8B6672;
        font-size:13px;
    ">
        🎓 Dashboard de estudiantes matriculados<br>
        Institución Universitaria Colegio Mayor de Antioquia<br>
        <b>Panel de análisis y visualización institucional</b>
    </div>
    """,
    unsafe_allow_html=True
)
