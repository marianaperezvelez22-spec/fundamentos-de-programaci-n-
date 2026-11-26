import streamlit as st
import pandas as pd
import plotly.express as px

# ==========================================
# 1. CONFIGURACIÓN
# ==========================================

st.set_page_config(
    page_title="Dashboard de Estudiantes",
    page_icon="🎓",
    layout="wide"
)

RUTA = "Database/Estudiantes_Matriculados_en_Programas_Académicos_-_Institución_Universitaria_Colegio_Mayor_de_Antioquia_20261126.csv"

COLUMNAS_FILTRO = {
    "Semestre": "SEMESTRE",
    "Tipo de inscripción": "TIPO INSCRIPCION",
    "Programa": "PROGRAMA",
    "Municipio": "MUNICIPIO",
    "Sexo biológico": "SEXO BIOLOGICO"
}

# ==========================================
# 2. CARGA DE DATOS
# ==========================================

@st.cache_data
def cargar_datos(ruta):
    datos = pd.read_csv(ruta)

    # Limpiar espacios en nombres de columnas
    datos.columns = datos.columns.str.strip()

    return datos

df = cargar_datos(RUTA)

# Validar columnas
columnas_faltantes = [
    columna for columna in COLUMNAS_FILTRO.values()
    if columna not in df.columns
]

if columnas_faltantes:
    st.error(
        f"Faltan estas columnas en el archivo: {columnas_faltantes}"
    )
    st.stop()

# ==========================================
# 3. ENCABEZADO
# ==========================================

st.title("🎓 Dashboard de estudiantes matriculados")

st.markdown(
    "Análisis interactivo de estudiantes matriculados "
    "por semestre, inscripción, programa, municipio y sexo biológico."
)

st.divider()

# ==========================================
# 4. FILTROS INTERRELACIONADOS
# ==========================================

st.sidebar.title("🔎 Panel de filtros")

# Valores seleccionados
filtros = {}

# Cada filtro se actualiza considerando los demás filtros
for nombre, columna in COLUMNAS_FILTRO.items():

    # Aplicar todos los filtros excepto el actual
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

# ==========================================
# 5. APLICAR TODOS LOS FILTROS
# ==========================================

df_filtrado = df.copy()

for nombre, columna in COLUMNAS_FILTRO.items():

    seleccion = filtros[nombre]

    if seleccion:
        df_filtrado = df_filtrado[
            df_filtrado[columna].isin(seleccion)
        ]

# ==========================================
# 6. INDICADORES PRINCIPALES
# ==========================================

st.subheader("📊 Resumen general")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total estudiantes",
    f"{len(df_filtrado):,}"
)

col2.metric(
    "Programas",
    df_filtrado["PROGRAMA"].nunique()
)

col3.metric(
    "Municipios",
    df_filtrado["MUNICIPIO"].nunique()
)

col4.metric(
    "Semestres",
    df_filtrado["SEMESTRE"].nunique()
)

st.divider()

# ==========================================
# 7. FUNCIÓN PARA GENERAR GRÁFICOS
# ==========================================

def crear_grafico(datos, columna, titulo, color):

    resumen = (
        datos[columna]
        .fillna("Sin información")
        .astype(str)
        .value_counts()
        .reset_index()
    )

    resumen.columns = [columna, "Cantidad"]

    fig = px.bar(
        resumen,
        x=columna,
        y="Cantidad",
        title=titulo,
        color_discrete_sequence=[color],
        text="Cantidad"
    )

    fig.update_traces(
        textposition="outside"
    )

    fig.update_layout(
        template="plotly_white",
        showlegend=False,
        xaxis_title="",
        yaxis_title="Cantidad de estudiantes",
        margin=dict(l=20, r=20, t=60, b=20)
    )

    fig.update_xaxes(tickangle=-35)

    return fig

# ==========================================
# 8. GRÁFICOS POR CATEGORÍA
# ==========================================

st.subheader("📈 Análisis por categorías")

# Primera fila
col1, col2 = st.columns(2)

with col1:
    st.plotly_chart(
        crear_grafico(
            df_filtrado,
            "SEMESTRE",
            "Estudiantes por semestre",
            "#2878B5"
        ),
        use_container_width=True
    )

with col2:
    st.plotly_chart(
        crear_grafico(
            df_filtrado,
            "TIPO INSCRIPCION",
            "Estudiantes por tipo de inscripción",
            "#17A589"
        ),
        use_container_width=True
    )

# Segunda fila
col3, col4 = st.columns(2)

with col3:
    st.plotly_chart(
        crear_grafico(
            df_filtrado,
            "PROGRAMA",
            "Estudiantes por programa",
            "#8E44AD"
        ),
        use_container_width=True
    )

with col4:
    st.plotly_chart(
        crear_grafico(
            df_filtrado,
            "MUNICIPIO",
            "Estudiantes por municipio",
            "#E67E22"
        ),
        use_container_width=True
    )

# Tercera fila
st.plotly_chart(
    crear_grafico(
        df_filtrado,
        "SEXO BIOLOGICO",
        "Distribución por sexo biológico",
        "#D35400"
    ),
    use_container_width=True
)

# ==========================================
# 9. TABLA DE DATOS OCULTA
# ==========================================

st.divider()

with st.expander("📋 Consultar tabla de datos (clic para desplegar)"):

    st.subheader("Registros de estudiantes")

    st.caption(
        f"Se encontraron {len(df_filtrado):,} registros "
        "con los filtros seleccionados."
    )

    st.dataframe(
        df_filtrado,
        use_container_width=True,
        hide_index=True
    )

    # Descargar datos filtrados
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
# 10. PIE DE PÁGINA
# ==========================================

st.divider()

st.caption(
    "Dashboard de estudiantes matriculados | "
    "Institución Universitaria Colegio Mayor de Antioquia"
)