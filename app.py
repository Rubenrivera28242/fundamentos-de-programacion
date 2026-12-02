import os
import re

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="Análisis de Matrículas",
    page_icon="🎓",
    layout="wide",
)

PALETA = ["#4F7D32", "#FFD16A", "#F5B52E", "#D9361E"]
RUTA_DATOS = os.path.join(
    "database",
    "Valor_de_Matricula_-_Programas_Universidad_Colegio_Mayor_de_Cundinamarca_20261126.csv",
)
COLUMNAS = {
    "programa": "PROGRAMA",
    "ingreso": "NIVEL DE INGRESOS",
    "ingreso_maximo": "NIVEL DE INGRESO MAXIMO",
    "matricula": "VALOR DE MATRICULA",
    "smlmv": "Valor en SMLMV",
}

st.markdown(
    f"""
    <style>
    .main-title {{
        color: {PALETA[0]};
        font-weight: 800;
        font-size: 2.3rem;
        margin-bottom: 0;
    }}
    .sub-title {{
        color: #555;
        font-size: 1.1rem;
        margin-bottom: 1.2rem;
    }}
    div[data-testid="metric-container"] {{
        background: #FAFAFA;
        border-left: 6px solid {PALETA[0]};
        padding: 15px;
        border-radius: 8px;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)


def convertir_a_numero(valor):
    """Convierte importes colombianos y valores decimales con coma a número."""
    if pd.isna(valor):
        return float("nan")

    texto = str(valor).strip()
    if not texto or texto.lower() in {"nan", "en adelante"}:
        return float("nan")

    texto = re.sub(r"[^\d,.\-]", "", texto)
    if "," in texto:
        texto = texto.replace(".", "").replace(",", ".")
    elif texto.count(".") > 1 or re.fullmatch(r"\d{1,3}(\.\d{3})+", texto):
        texto = texto.replace(".", "")

    return pd.to_numeric(texto, errors="coerce")


@st.cache_data
def cargar_datos(ruta):
    if not os.path.exists(ruta):
        raise FileNotFoundError(f"No se encontró el archivo de datos: {ruta}")

    errores_lectura = []
    for encoding in ("utf-8-sig", "latin-1", "cp1252"):
        try:
            datos = pd.read_csv(ruta, encoding=encoding)
            break
        except UnicodeDecodeError as error:
            errores_lectura.append(str(error))
    else:
        raise ValueError(
            "No se pudo decodificar el CSV con las codificaciones compatibles."
        ) from UnicodeError("; ".join(errores_lectura))

    datos.columns = datos.columns.str.strip()
    faltantes = set(COLUMNAS.values()) - set(datos.columns)
    if faltantes:
        raise ValueError(
            "Faltan columnas requeridas en el CSV: " + ", ".join(sorted(faltantes))
        )

    datos["Ingreso mínimo (COP)"] = datos[COLUMNAS["ingreso"]].map(
        convertir_a_numero
    )
    datos["Ingreso máximo (COP)"] = datos[COLUMNAS["ingreso_maximo"]].map(
        convertir_a_numero
    )
    datos["Matrícula (COP)"] = datos[COLUMNAS["matricula"]].map(convertir_a_numero)
    datos["SMLMV numérico"] = (
        datos[COLUMNAS["smlmv"]]
        .astype("string")
        .str.extract(r"(\d+(?:[,.]\d+)?)", expand=False)
        .str.replace(",", ".", regex=False)
        .pipe(pd.to_numeric, errors="coerce")
    )
    return datos


try:
    df = cargar_datos(RUTA_DATOS)
except (FileNotFoundError, ValueError, OSError) as error:
    st.error(str(error))
    st.stop()

st.markdown(
    '<p class="main-title">🎓 Análisis de matrícula por programa</p>',
    unsafe_allow_html=True,
)
st.markdown(
    '<p class="sub-title">Universidad Colegio Mayor de Cundinamarca</p>',
    unsafe_allow_html=True,
)

# Filtros en cascada: el nivel disponible depende del programa seleccionado.
st.sidebar.header("🔍 Filtros")
programas = sorted(df[COLUMNAS["programa"]].dropna().unique().tolist())
programa_seleccionado = st.sidebar.selectbox(
    "Programa", ["Todos"] + programas
)

df_filtrado = df.copy()
if programa_seleccionado != "Todos":
    df_filtrado = df_filtrado[
        df_filtrado[COLUMNAS["programa"]] == programa_seleccionado
    ]

niveles_ingreso = sorted(df_filtrado[COLUMNAS["ingreso"]].dropna().unique().tolist())
nivel_seleccionado = st.sidebar.selectbox(
    "Nivel de ingreso", ["Todos"] + niveles_ingreso
)
if nivel_seleccionado != "Todos":
    df_filtrado = df_filtrado[df_filtrado[COLUMNAS["ingreso"]] == nivel_seleccionado]

min_matricula = float(df["Matrícula (COP)"].min())
max_matricula = float(df["Matrícula (COP)"].max())
rango_matricula = st.sidebar.slider(
    "Valor de matrícula (COP)",
    min_value=min_matricula,
    max_value=max_matricula,
    value=(min_matricula, max_matricula),
    format="$%.0f",
)
df_filtrado = df_filtrado[
    df_filtrado["Matrícula (COP)"].between(*rango_matricula)
]

min_smlmv = float(df["SMLMV numérico"].min())
max_smlmv = float(df["SMLMV numérico"].max())
rango_smlmv = st.sidebar.slider(
    "Valor en SMLMV",
    min_value=min_smlmv,
    max_value=max_smlmv,
    value=(min_smlmv, max_smlmv),
    step=0.1,
    format="%.1f",
)
df_filtrado = df_filtrado[df_filtrado["SMLMV numérico"].between(*rango_smlmv)]

if df_filtrado.empty:
    st.warning("No hay registros que coincidan con los filtros seleccionados.")
    st.stop()

col1, col2, col3, col4 = st.columns(4)
col1.metric("Registros", f"{len(df_filtrado):,}")
col2.metric("Programas", f"{df_filtrado[COLUMNAS['programa']].nunique():,}")
col3.metric("Matrícula promedio", f"${df_filtrado['Matrícula (COP)'].mean():,.0f}")
col4.metric("Promedio en SMLMV", f"{df_filtrado['SMLMV numérico'].mean():.1f}")
st.markdown("---")

tab_ingreso, tab_ingreso_max, tab_matricula, tab_smlmv = st.tabs(
    [
        "Nivel de ingreso",
        "Nivel de ingreso máximo",
        "Valor de matrícula",
        "Valor en SMLMV",
    ]
)

def crear_grafico(x, titulo, etiqueta_x, hover_data=None):
    datos_grafico = df_filtrado.dropna(subset=[x])
    if datos_grafico.empty:
        st.info("No hay valores numéricos disponibles para este gráfico.")
        return

    fig = px.scatter(
        datos_grafico,
        x=x,
        y=COLUMNAS["programa"],
        color=COLUMNAS["ingreso"],
        hover_data=hover_data,
        color_discrete_sequence=PALETA,
        title=titulo,
    )
    fig.update_traces(marker={"size": 11, "opacity": 0.85})
    fig.update_layout(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        xaxis_title=etiqueta_x,
        yaxis_title="Programa",
        legend_title_text="Nivel de ingreso",
        height=max(480, min(850, 34 * datos_grafico[COLUMNAS["programa"]].nunique())),
        margin={"l": 10, "r": 20, "t": 65, "b": 10},
    )
    st.plotly_chart(fig, width="stretch")


with tab_ingreso:
    crear_grafico(
        "Ingreso mínimo (COP)",
        "Nivel de ingreso por programa",
        "Límite inferior del nivel de ingreso (COP)",
        hover_data={
            COLUMNAS["ingreso"]: True,
            COLUMNAS["ingreso_maximo"]: True,
            "Ingreso mínimo (COP)": ":,.0f",
        },
    )
    st.caption(
        "Compara los límites inferiores de los rangos de ingreso asociados a "
        "cada programa. El color identifica el nivel de ingreso del registro."
    )

with tab_ingreso_max:
    crear_grafico(
        "Ingreso máximo (COP)",
        "Límite máximo de ingreso por programa",
        "Límite superior del nivel de ingreso (COP)",
        hover_data={
            COLUMNAS["ingreso"]: True,
            COLUMNAS["ingreso_maximo"]: True,
            "Ingreso máximo (COP)": ":,.0f",
        },
    )
    st.caption(
        "Muestra el tope de ingreso de cada rango. Los registros «En Adelante» "
        "no aparecen en el eje numérico porque no tienen un límite superior definido."
    )

with tab_matricula:
    crear_grafico(
        "Matrícula (COP)",
        "Valor de matrícula por programa",
        "Valor de matrícula (COP)",
        hover_data={
            COLUMNAS["ingreso"]: True,
            "Matrícula (COP)": ":,.0f",
            COLUMNAS["matricula"]: True,
        },
    )
    st.caption(
        "Relaciona el costo de matrícula con cada programa y rango de ingreso "
        "para observar cómo varía el valor entre niveles."
    )

with tab_smlmv:
    crear_grafico(
        "SMLMV numérico",
        "Valor de matrícula expresado en SMLMV",
        "Valor (SMLMV)",
        hover_data={
            COLUMNAS["ingreso"]: True,
            COLUMNAS["smlmv"]: True,
            "SMLMV numérico": ":.1f",
        },
    )
    st.caption(
        "Compara la equivalencia de la matrícula en salarios mínimos legales "
        "mensuales vigentes para los distintos programas y niveles de ingreso."
    )

with st.expander("📋 Mostrar tabla de datos", expanded=False):
    st.dataframe(
        df_filtrado[list(COLUMNAS.values())],
        width="stretch",
        hide_index=True,
    )
