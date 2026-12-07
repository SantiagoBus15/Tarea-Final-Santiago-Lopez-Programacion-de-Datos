# app.py
# Dashboard interactivo: IBM HR Analytics Employee Attrition & Performance
# Ejecutar: streamlit run app.py

import io
import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st
from scipy.stats import ttest_ind

st.set_page_config(
    page_title="Analítica de talento | IBM HR",
    page_icon="📊",
    layout="wide",
)

st.title("📊 Analítica de talento: rotación y remuneración")
st.caption(
    "Exploración interactiva del dataset IBM HR Analytics Employee Attrition & Performance"
)

st.info(
    "Aviso: este conjunto de datos es de carácter simulado y se utiliza con fines "
    "educativos y de análisis. Las asociaciones observadas no implican causalidad "
    "ni deben interpretarse, por sí solas, como evidencia para tomar decisiones "
    "sobre personas."
)

REQUIRED = {"Department", "Age", "MonthlyIncome", "Attrition", "JobLevel"}
EXPECTED_COLUMNS = [
    "Age", "Attrition", "BusinessTravel", "DailyRate", "Department",
    "DistanceFromHome", "Education", "EducationField", "EmployeeCount",
    "EmployeeNumber", "EnvironmentSatisfaction", "Gender", "HourlyRate",
    "JobInvolvement", "JobLevel", "JobRole", "JobSatisfaction",
    "MaritalStatus", "MonthlyIncome", "MonthlyRate", "NumCompaniesWorked",
    "Over18", "OverTime", "PercentSalaryHike", "PerformanceRating",
    "RelationshipSatisfaction", "StandardHours", "StockOptionLevel",
    "TotalWorkingYears", "TrainingTimesLastYear", "WorkLifeBalance",
    "YearsAtCompany", "YearsInCurrentRole", "YearsSinceLastPromotion",
    "YearsWithCurrManager",
]

@st.cache_data
def read_csv(file_bytes: bytes) -> pd.DataFrame:
    return pd.read_csv(io.BytesIO(file_bytes))

def clean_data(data: pd.DataFrame) -> pd.DataFrame:
    df = data.copy()
    for col in ["Age", "MonthlyIncome", "JobLevel"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df["Department"] = df["Department"].astype("string").str.strip()
    df["Attrition"] = df["Attrition"].astype("string").str.strip().str.title()
    df = df.dropna(subset=list(REQUIRED))
    df = df[df["Attrition"].isin(["Yes", "No"])]
    return df

with st.sidebar:
    st.header("Datos y filtros")
    uploaded = st.file_uploader("Carga el archivo CSV", type=["csv"])
    st.caption(
        "Si no cargas un archivo, la aplicación buscará "
        "`WA_Fn-UseC_-HR-Employee-Attrition.csv` en la misma carpeta."
    )

    if uploaded is not None:
        raw = read_csv(uploaded.getvalue())
    else:
        try:
            raw = pd.read_csv("WA_Fn-UseC_-HR-Employee-Attrition.csv")
        except FileNotFoundError:
            st.warning("No se encontró el CSV local. Carga el archivo para continuar.")
            st.stop()

    missing = REQUIRED - set(raw.columns)
    if missing:
        st.error("Faltan columnas necesarias: " + ", ".join(sorted(missing)))
        st.stop()

    df_all = clean_data(raw)
    if df_all.empty:
        st.error("No hay registros válidos después de revisar las columnas requeridas.")
        st.stop()

    departments = ["Todos"] + sorted(df_all["Department"].dropna().unique().tolist())
    selected_department = st.selectbox("Departamento", departments, index=0)

    min_age = int(np.floor(df_all["Age"].min()))
    max_age = int(np.ceil(df_all["Age"].max()))
    age_range = st.slider(
        "Rango de edad",
        min_value=min_age,
        max_value=max_age,
        value=(min_age, max_age),
        step=1,
    )

filtered = df_all.copy()
if selected_department != "Todos":
    filtered = filtered[filtered["Department"] == selected_department]
filtered = filtered[filtered["Age"].between(age_range[0], age_range[1])]

# Encabezado de exploración y métricas
st.header("1. Exploración de datos")
st.write(
    "Utiliza los controles de la barra lateral para delimitar el departamento y "
    "el rango de edad. La tabla, las métricas, los gráficos y la prueba estadística "
    "se recalculan con la selección actual."
)

if filtered.empty:
    st.warning("No hay registros para la combinación de filtros seleccionada.")
    st.stop()

income_mean = filtered["MonthlyIncome"].mean()
income_std = filtered["MonthlyIncome"].std()
age_mean = filtered["Age"].mean()
record_count = len(filtered)
attrition_rate = (filtered["Attrition"] == "Yes").mean() * 100

m1, m2, m3, m4 = st.columns(4)
m1.metric("Registros", f"{record_count:,}")
m2.metric("Ingreso mensual medio", f"${income_mean:,.0f}")
m3.metric("Desviación estándar del ingreso", f"${income_std:,.0f}" if pd.notna(income_std) else "No disponible")
m4.metric("Rotación observada", f"{attrition_rate:.1f}%")

m5, m6 = st.columns(2)
m5.metric("Edad media", f"{age_mean:.1f} años")
m6.metric("Ingreso mensual mediano", f"${filtered['MonthlyIncome'].median():,.0f}")

with st.expander("Vista previa y tabla interactiva", expanded=True):
    display_cols = [
        c for c in [
            "EmployeeNumber", "Department", "Age", "Attrition",
            "MonthlyIncome", "JobLevel", "JobRole", "YearsAtCompany",
        ] if c in filtered.columns
    ]
    st.dataframe(
        filtered[display_cols],
        use_container_width=True,
        hide_index=True,
        column_config={
            "MonthlyIncome": st.column_config.NumberColumn("Ingreso mensual", format="$%d"),
            "Age": st.column_config.NumberColumn("Edad", format="%d años"),
            "Attrition": st.column_config.TextColumn("Rotación"),
            "Department": st.column_config.TextColumn("Departamento"),
            "JobLevel": st.column_config.NumberColumn("Nivel del puesto", format="%d"),
        },
    )
    st.download_button(
        "Descargar datos filtrados (CSV)",
        data=filtered.to_csv(index=False).encode("utf-8"),
        file_name="datos_rrhh_filtrados.csv",
        mime="text/csv",
    )

st.caption(
    f"Calidad y cobertura: {len(df_all):,} registros válidos de {len(raw):,} filas "
    f"originales. Los filtros se aplican sobre {len(df_all):,} registros."
)

# Visualizaciones
st.header("2. Visualizaciones")
left, right = st.columns(2)

with left:
    attrition_counts = (
        filtered.groupby(["Department", "Attrition"], observed=False)
        .size().reset_index(name="Cantidad")
    )
    fig_bar = px.bar(
        attrition_counts,
        x="Department",
        y="Cantidad",
        color="Attrition",
        barmode="group",
        category_orders={"Attrition": ["No", "Yes"]},
        color_discrete_map={"No": "#2A9D8F", "Yes": "#E76F51"},
        labels={"Department": "Departamento", "Cantidad": "Número de personas", "Attrition": "¿Se retiró?"},
        title="Registros por departamento y estado de rotación",
    )
    fig_bar.update_layout(legend_title_text="¿Se retiró?")
    st.plotly_chart(fig_bar, use_container_width=True)

with right:
    fig_box = px.box(
        filtered,
        x="Attrition",
        y="MonthlyIncome",
        color="Attrition",
        points="outliers",
        category_orders={"Attrition": ["No", "Yes"]},
        color_discrete_map={"No": "#2A9D8F", "Yes": "#E76F51"},
        labels={"Attrition": "¿Se retiró?", "MonthlyIncome": "Ingreso mensual"},
        title="Distribución del ingreso mensual según rotación",
    )
    st.plotly_chart(fig_box, use_container_width=True)

left, right = st.columns(2)
with left:
    pie_data = (
        filtered["Attrition"].value_counts()
        .rename_axis("Attrition").reset_index(name="Cantidad")
    )
    pie_data["Estado"] = pie_data["Attrition"].map({"No": "Permanece", "Yes": "Se retira"})
    fig_pie = px.pie(
        pie_data,
        names="Estado",
        values="Cantidad",
        hole=0.42,
        color="Estado",
        color_discrete_map={"Permanece": "#2A9D8F", "Se retira": "#E76F51"},
        title="Proporción de permanencia y retiro",
    )
    fig_pie.update_traces(textposition="inside", textinfo="percent+label")
    st.plotly_chart(fig_pie, use_container_width=True)

with right:
    fig_scatter = px.scatter(
        filtered,
        x="JobLevel",
        y="MonthlyIncome",
        color="Attrition",
        hover_data=[c for c in ["Department", "Age", "JobRole"] if c in filtered.columns],
        category_orders={"Attrition": ["No", "Yes"]},
        color_discrete_map={"No": "#2A9D8F", "Yes": "#E76F51"},
        labels={
            "JobLevel": "Nivel del puesto",
            "MonthlyIncome": "Ingreso mensual",
            "Attrition": "¿Se retiró?",
        },
        title="Nivel del puesto e ingreso mensual",
    )
    st.plotly_chart(fig_scatter, use_container_width=True)

# Validación estadística
st.header("3. Validación estadística")
st.write(
    "Se compara el ingreso mensual de quienes permanecen en la organización con "
    "el de quienes se retiran mediante una prueba t de Welch. Esta prueba permite "
    "comparar dos medias sin asumir que ambos grupos tienen la misma variabilidad."
)

st.caption(
    "Hipótesis nula: los dos grupos tienen el mismo ingreso mensual medio. "
    "Hipótesis alternativa: sus medias son diferentes (prueba bilateral). "
    "Nivel de significación utilizado: 5%."
)

stayers = filtered.loc[filtered["Attrition"] == "No", "MonthlyIncome"].dropna()
leavers = filtered.loc[filtered["Attrition"] == "Yes", "MonthlyIncome"].dropna()

test_col1, test_col2, test_col3 = st.columns(3)
test_col1.metric("Personas que permanecen", f"{len(stayers):,}")
test_col2.metric("Personas que se retiran", f"{len(leavers):,}")
if len(stayers) >= 2 and len(leavers) >= 2:
    test_result = ttest_ind(stayers, leavers, equal_var=False, nan_policy="omit")
    p_value = float(test_result.pvalue)
    t_stat = float(test_result.statistic)
    test_col3.metric("Valor p (Welch)", f"{p_value:.4f}")
    st.write(f"**Estadístico t:** {t_stat:.3f}")
    if p_value < 0.05:
        st.success(
            "Con este filtro, la diferencia entre los ingresos medios es "
            "estadísticamente significativa al 5%. Esto no demuestra que el "
            "ingreso cause la rotación."
        )
    else:
        st.info(
            "Con este filtro, no se observa evidencia estadística suficiente "
            "para afirmar que los ingresos medios sean diferentes al 5%. "
            "Esto no demuestra que los grupos sean idénticos."
        )
    st.write(
        f"**Ingreso medio de quienes permanecen:** ${stayers.mean():,.0f}  \n"
        f"**Ingreso medio de quienes se retiran:** ${leavers.mean():,.0f}"
    )
else:
    test_col3.metric("Valor p (Welch)", "No calculable")
    st.warning(
        "Se necesitan al menos dos observaciones válidas en cada grupo para "
        "calcular la prueba t de Welch con los filtros actuales."
    )

# Hallazgos y narrativa para audiencia no técnica
st.header("4. Hallazgos e interpretación para Recursos Humanos")

if len(leavers) > 0 and len(stayers) > 0:
    income_gap = leavers.mean() - stayers.mean()
    if income_gap < 0:
        income_summary = (
            f"En esta selección, el ingreso mensual medio de las personas que se "
            f"retiraron es ${abs(income_gap):,.0f} menor que el de quienes permanecen."
        )
    elif income_gap > 0:
        income_summary = (
            f"En esta selección, el ingreso mensual medio de las personas que se "
            f"retiraron es ${income_gap:,.0f} mayor que el de quienes permanecen."
        )
    else:
        income_summary = (
            "En esta selección, los ingresos mensuales medios de ambos grupos coinciden."
        )
else:
    income_summary = (
        "Con los filtros actuales no hay suficientes observaciones en ambos grupos "
        "para comparar sus ingresos medios."
    )

top_department = (
    filtered["Department"].value_counts().idxmax()
    if not filtered.empty else "No disponible"
)
attrition_text = (
    f"La proporción de retiros dentro de los registros filtrados es del "
    f"{attrition_rate:.1f}%."
)

narrative = f"""
Este panel permite revisar algunos indicadores de la experiencia laboral desde
una perspectiva práctica de gestión de personas. La selección actual incluye
**{record_count:,} registros**, correspondientes a **{selected_department.lower() if selected_department != 'Todos' else 'todos los departamentos'}**
y a personas entre **{age_range[0]} y {age_range[1]} años**. La edad media del grupo
es de **{age_mean:.1f} años**, mientras que el ingreso mensual medio es de
**${income_mean:,.0f}**. La desviación estándar del ingreso, de
**${income_std:,.0f}**, describe cuánto varían los salarios alrededor de ese
promedio; una dispersión amplia indica que conviven remuneraciones bastante
distintas dentro de la selección.

{attrition_text} La comparación de ingresos muestra lo siguiente: {income_summary}
El gráfico de cajas ayuda a observar no solo los promedios, sino también la
dispersión y los valores alejados del centro. El gráfico de dispersión permite
examinar cómo se distribuyen los ingresos entre los distintos niveles de puesto.
Estas vistas pueden orientar preguntas para una revisión interna, por ejemplo,
si conviene estudiar las trayectorias profesionales, la equidad salarial, las
oportunidades de desarrollo o las condiciones de trabajo en determinados grupos.

La prueba t de Welch aporta una comprobación estadística de la diferencia entre
los ingresos medios de quienes permanecen y quienes se retiran. Su resultado
debe leerse junto con el tamaño de los grupos y el contexto organizacional; un
valor p pequeño no mide la importancia práctica de una diferencia. Si el valor
p no es pequeño, tampoco significa que las experiencias de ambos grupos sean
idénticas. Los resultados cambian al modificar los filtros, por lo que es útil
comparar segmentos con cautela y evitar conclusiones basadas en grupos muy
pequeños.

**Recomendación de uso:** emplear estos resultados como punto de partida para
formular preguntas y profundizar con información cualitativa y otros indicadores,
no como una herramienta automática para evaluar a empleados o decidir medidas
individuales. Los datos son simulados y las asociaciones observadas no implican
causalidad: no permiten concluir que el salario, la edad, el departamento o el
nivel del puesto provoquen una salida. Antes de actuar, Recursos Humanos debería
contrastar cualquier patrón con el contexto del negocio, las políticas vigentes
y conversaciones respetuosas con las personas involucradas.
"""
st.markdown(narrative)

st.caption(
    "Nota metodológica: los resultados describen únicamente los registros incluidos "
    "en el archivo y los filtros seleccionados. La prueba es bilateral y utiliza "
    "varianzas desiguales (Welch). No se realizan inferencias causales."
)

with st.expander("Diccionario breve de variables"):
    st.markdown(
        "- **Department:** área o departamento de la persona.\n"
        "- **Age:** edad en años.\n"
        "- **MonthlyIncome:** ingreso mensual registrado.\n"
        "- **Attrition:** indica si la persona dejó la organización (Yes/No).\n"
        "- **JobLevel:** nivel del puesto."
    )
