import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from pathlib import Path

# Configuración de la página
st.set_page_config(
    page_title="IBM HR Analytics",
    page_icon="📊",
    layout="wide"
)

sns.set_theme(style="whitegrid")

# Carga del dataset
@st.cache_data
def cargar_datos():
    ruta = Path(__file__).parent / "dataset.csv"
    return pd.read_csv(ruta, encoding="utf-8-sig")

df = cargar_datos()

# Título
st.title("📊 IBM HR Analytics - Rotación de empleados")

st.markdown("""
Dashboard interactivo para analizar la rotación de empleados,
sus ingresos mensuales y características laborales.
""")

# Filtros interactivos
st.sidebar.header("Filtros de información")

departamento = st.sidebar.selectbox(
    "Departamento",
    ["Todos"] + sorted(df["Department"].unique().tolist())
)

edad = st.sidebar.slider(
    "Rango de edad",
    min_value=int(df["Age"].min()),
    max_value=int(df["Age"].max()),
    value=(int(df["Age"].min()), int(df["Age"].max()))
)

# Aplicación de filtros
df_filtrado = df[
    df["Age"].between(edad[0], edad[1])
].copy()

if departamento != "Todos":
    df_filtrado = df_filtrado[
        df_filtrado["Department"] == departamento
    ]

if df_filtrado.empty:
    st.warning("No existen registros para los filtros seleccionados.")
    st.stop()

# Traducción de categorías
df_filtrado["Rotacion"] = df_filtrado["Attrition"].map({
    "Yes": "Se retira",
    "No": "Permanece"
})

# ==========================================
# SECCIÓN 1 - EXPLORACIÓN DE DATOS
# ==========================================

st.header("1. Exploración de datos")

total = len(df_filtrado)
retiros = (df_filtrado["Attrition"] == "Yes").sum()
tasa = retiros / total * 100

media = df_filtrado["MonthlyIncome"].mean()
desviacion = df_filtrado["MonthlyIncome"].std()

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total de empleados", f"{total:,}")
col2.metric("Ingreso promedio", f"{media:,.2f}")
col3.metric(
    "Desviación estándar",
    f"{desviacion:,.2f}" if pd.notna(desviacion)
    else "No disponible"
)
col4.metric("Rotación de empleados", f"{tasa:.2f}%")

st.caption("Ingresos expresados en unidades monetarias del dataset.")

st.subheader("Registros seleccionados")

st.dataframe(
    df_filtrado,
    use_container_width=True,
    hide_index=True
)

# ==========================================
# SECCIÓN 2 - VISUALIZACIONES
# ==========================================

st.header("2. Visualizaciones")

col1, col2 = st.columns(2)

# Gráfico 1 - Frecuencia de rotación
with col1:

    fig, ax = plt.subplots(figsize=(7, 4))

    sns.countplot(
        data=df_filtrado,
        x="Rotacion",
        order=["Permanece", "Se retira"],
        color="steelblue",
        ax=ax
    )

    ax.set_title("Cantidad de empleados según rotación")
    ax.set_xlabel("Situación laboral")
    ax.set_ylabel("Número de empleados")

    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

# Gráfico 2 - Distribución de ingresos
with col2:

    fig, ax = plt.subplots(figsize=(7, 4))

    sns.boxplot(
        data=df_filtrado,
        x="Rotacion",
        y="MonthlyIncome",
        order=["Permanece", "Se retira"],
        ax=ax
    )

    ax.set_title("Ingresos mensuales según rotación")
    ax.set_xlabel("Situación laboral")
    ax.set_ylabel("Ingreso mensual")

    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

col3, col4 = st.columns(2)

# Gráfico 3 - Proporción de empleados
with col3:

    conteos = df_filtrado["Rotacion"].value_counts()

    fig, ax = plt.subplots(figsize=(6, 5))

    ax.pie(
        conteos.values,
        labels=conteos.index,
        autopct="%1.1f%%",
        startangle=90,
        colors=["steelblue", "orange"]
    )

    ax.set_title("Proporción de empleados según rotación")

    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

# Gráfico 4 - Nivel del cargo e ingresos
with col4:

    fig, ax = plt.subplots(figsize=(7, 5))

    sns.scatterplot(
        data=df_filtrado,
        x="JobLevel",
        y="MonthlyIncome",
        hue="Rotacion",
        alpha=0.6,
        ax=ax
    )

    ax.set_title("Relación entre nivel del cargo e ingresos")
    ax.set_xlabel("Nivel del cargo")
    ax.set_ylabel("Ingreso mensual")
    ax.legend(title="Situación laboral")

    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

# ==========================================
# SECCIÓN 3 - VALIDACIÓN ESTADÍSTICA
# ==========================================

st.header("3. Validación estadística")

st.caption("""
Resultado de la Tarea 3 sobre el conjunto completo de datos.
Esta prueba no cambia con los filtros del dashboard.
""")

grupo_si = df.loc[
    df["Attrition"] == "Yes", "MonthlyIncome"
].dropna()

grupo_no = df.loc[
    df["Attrition"] == "No", "MonthlyIncome"
].dropna()

resultado = stats.ttest_ind(
    grupo_si,
    grupo_no,
    equal_var=False
)

st.subheader("Prueba t de Welch")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Ingreso promedio de quienes se retiran",
    f"{grupo_si.mean():,.2f}"
)

col2.metric(
    "Ingreso promedio de quienes permanecen",
    f"{grupo_no.mean():,.2f}"
)

col3.metric("Valor p", f"{resultado.pvalue:.2e}")

st.write(f"Estadístico t: {resultado.statistic:.4f}")

if resultado.pvalue < 0.05:
    st.success("""
    Se identificó una diferencia estadísticamente significativa
    entre los ingresos promedio de ambos grupos.
    """)
else:
    st.info("""
    No se encontró evidencia estadística suficiente para
    establecer una diferencia entre los ingresos promedio.
    """)

st.write("""
Los resultados permiten identificar diferencias entre los grupos,
pero no demuestran que el ingreso sea la causa de la rotación.
""")

# ==========================================
# SECCIÓN 4 - HALLAZGOS
# ==========================================

st.header("4. Hallazgos y recomendaciones")

st.info("""
Sección destinada a la narrativa analítica y a los resultados
del ejercicio IA T4-C.
""")

st.subheader("¿Qué analicé?")

st.write("""
Se analizaron las características laborales de los empleados
del dataset IBM HR Analytics Employee Attrition & Performance.
""")

st.subheader("¿Qué encontré?")

st.write("""
En el análisis exploratorio se identificaron diferencias en los
ingresos mensuales entre los empleados que permanecen en la
organización y quienes se retiran.
""")

st.subheader("¿Qué significa?")

st.write("""
Los ingresos y las características laborales son aspectos
que pueden estudiarse al evaluar la rotación del personal.
""")

st.subheader("¿Qué se recomendaría?")

st.write("""
Revisar las condiciones laborales y profundizar en los factores
asociados con la permanencia de los empleados.
""")

st.warning("""
El dataset contiene información simulada. Los resultados
no deben interpretarse como evidencia causal.
""")

# Pie de página
st.divider()

st.markdown("""
**Autor:** Santiago Andrés López Bustos

**Universidad:** Universidad Nacional Abierta y a Distancia - UNAD

**Curso:** Programación para el análisis de datos

**Actividad:** Tarea 4 - Comunicación de resultados
mediante dashboard interactivo.
""")