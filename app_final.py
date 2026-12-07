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
COLORES = {"Permanece": "#287D8E", "Se retira": "#D97732"}
DEPARTAMENTOS = {"Todos": "Todos", "Sales": "Ventas", "Research & Development": "Investigación y desarrollo", "Human Resources": "Recursos humanos"}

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
    ["Todos"] + sorted(df["Department"].unique().tolist()),
    format_func=lambda x: DEPARTAMENTOS.get(x, x)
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

columnas = {"Age": "Edad", "Department": "Departamento", "JobRole": "Cargo", "JobLevel": "Nivel del cargo", "MonthlyIncome": "Ingreso mensual", "YearsAtCompany": "Antigüedad", "Rotacion": "Situación laboral"}
tabla = df_filtrado[list(columnas)].rename(columns=columnas).copy()
tabla["Departamento"] = tabla["Departamento"].replace(DEPARTAMENTOS)
st.dataframe(tabla, hide_index=True)
st.download_button("Descargar registros filtrados", df_filtrado[df.columns].to_csv(index=False).encode("utf-8-sig"), "registros_filtrados.csv", "text/csv")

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
        hue="Rotacion",
        palette=COLORES,
        legend=False,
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
        hue="Rotacion",
        palette=COLORES,
        legend=False,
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
        colors=[COLORES[x] for x in conteos.index]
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
        palette=COLORES,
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

@st.cache_data
def prueba_welch(datos):
    grupo_si = datos.loc[datos["Attrition"] == "Yes", "MonthlyIncome"].dropna()
    grupo_no = datos.loc[datos["Attrition"] == "No", "MonthlyIncome"].dropna()
    resultado = stats.ttest_ind(grupo_si, grupo_no, equal_var=False)
    return grupo_si, grupo_no, resultado

grupo_si, grupo_no, resultado = prueba_welch(df)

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

st.caption("Hallazgos generales de la Tarea 3: corresponden a los 1.470 registros, independientemente de los filtros activos.")

st.subheader("¿Qué analicé?")
st.write("""
Se revisaron las características laborales de 1.470 empleados del conjunto de datos simulado IBM HR Analytics Employee Attrition & Performance. El análisis se centró en la permanencia del personal, la edad, la antigüedad, el ingreso mensual y el nivel del cargo.
""")
st.subheader("¿Qué encontré?")
st.write("""
De los empleados analizados, 237 registraron su retiro, lo que equivale al 16,12 %. Quienes se retiraron tenían una edad promedio de 33,6 años y una antigüedad de 5,1 años, frente a 37,6 y 7,4 años de quienes permanecieron. El ingreso promedio también fue menor en el grupo que se retiró: 4.787,09 frente a 6.832,74 unidades monetarias. Además, los empleados con cargos de mayor nivel tendían a recibir ingresos más altos.
""")
st.subheader("¿Qué significa?")
st.write("""
Las diferencias observadas ayudan a identificar aspectos que podrían revisarse al estudiar la permanencia del personal. El vínculo entre el nivel del cargo y la remuneración es fuerte, pero no demuestra que un ascenso por sí solo produzca un aumento salarial. Tampoco puede concluirse que un ingreso bajo sea la causa del retiro. La experiencia y las condiciones laborales podrían intervenir en estas relaciones.
""")
st.subheader("¿Qué se recomendaría?")
st.write("""
Se recomienda revisar las bandas salariales por nivel del cargo y las oportunidades de desarrollo profesional, así como estudiar las condiciones laborales de los empleados con menor antigüedad. Antes de aplicar medidas de retención, sería necesario contrastar estos patrones con información real de la organización, entrevistas y otros indicadores. Los datos son simulados y no permiten establecer causas ni justificar decisiones individuales.
""")
st.warning("El dataset es simulado y no tiene dimensión temporal. Los hallazgos no representan evidencia causal ni una medición real de una empresa.")

# Dos visualizaciones de apoyo a la narrativa, con los filtros activos
st.caption("Visualizaciones de apoyo: se actualizan con los filtros de la barra lateral.")
izq, der = st.columns(2)
with izq:
    fig, ax = plt.subplots(figsize=(7, 4))
    medias = df_filtrado.groupby("Rotacion")["MonthlyIncome"].mean().reindex(["Permanece", "Se retira"]).dropna()
    ax.bar(medias.index, medias.values, color=[COLORES[x] for x in medias.index])
    ax.set_title("Ingreso promedio según permanencia")
    ax.set_ylabel("Ingreso mensual promedio")
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)
with der:
    fig, ax = plt.subplots(figsize=(7, 4))
    sns.scatterplot(data=df_filtrado, x="JobLevel", y="MonthlyIncome", hue="Rotacion", palette=COLORES, alpha=.6, ax=ax)
    ax.set_title("Ingresos según nivel del cargo")
    ax.set_xlabel("Nivel del cargo")
    ax.set_ylabel("Ingreso mensual")
    ax.legend(title="Situación laboral")
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

# Pie de página
st.divider()

st.markdown("""
**Autor:** Santiago Andrés López Bustos

**Universidad:** Universidad Nacional Abierta y a Distancia - UNAD

**Curso:** Programación para el análisis de datos

**Actividad:** Tarea 4 - Comunicación de resultados
mediante dashboard interactivo.
""")