import os
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="IBM HR Analytics | EDA", page_icon="📊", layout="wide")

# ---------- Estilo ----------
st.markdown("""
<style>
    .block-container {padding-top: 1.5rem; padding-bottom: 2rem;}
    [data-testid="stMetric"] {background: #111827; border: 1px solid #263244;
        padding: 16px 18px; border-radius: 12px;}
    [data-testid="stMetricLabel"] {color: #cbd5e1;}
    [data-testid="stMetricValue"] {color: #f8fafc;}
    h1, h2, h3 {letter-spacing: -0.02em;}
    .subtitle {color: #94a3b8; margin-top: -12px;}
</style>
""", unsafe_allow_html=True)

st.title("📊 IBM HR Analytics")
st.markdown('<p class="subtitle">Employee Attrition & Performance · Exploratory Data Analysis</p>',
            unsafe_allow_html=True)

# ---------- Carga de datos ----------
@st.cache_data
def load_data(file):
    return pd.read_csv(file)

uploaded = st.sidebar.file_uploader("Carga tu archivo CSV", type=["csv"])
default_path = "WA_Fn-UseC_-HR-Employee-Attrition.csv"

if uploaded is not None:
    df_raw = load_data(uploaded)
elif os.path.exists(default_path):
    df_raw = pd.read_csv(default_path)
else:
    st.info("Carga el CSV del dataset IBM HR Analytics desde el panel izquierdo para comenzar.")
    st.markdown("""
    **Archivo esperado:** `WA_Fn-UseC_-HR-Employee-Attrition.csv`

    Puedes descargar el dataset de IBM HR Analytics desde Kaggle y subirlo aquí.
    """)
    st.stop()

df = df_raw.copy()
df.columns = [str(c).strip() for c in df.columns]

required_hint = ["Attrition"]
if "Attrition" not in df.columns:
    st.error("No encuentro la columna `Attrition`. Verifica que hayas cargado el dataset IBM HR Analytics correcto.")
    st.write("Columnas detectadas:", list(df.columns))
    st.stop()

# Conversión de tipos y columnas derivadas
for col in df.select_dtypes(include="object").columns:
    df[col] = df[col].astype(str).str.strip()

if "Attrition" in df.columns:
    df["Attrition"] = df["Attrition"].replace({"Yes": "Sí", "No": "No"})

# ---------- Filtros ----------
st.sidebar.header("🔎 Filtros")
filtered = df.copy()

def add_multiselect_filter(column, label=None):
    global filtered
    if column in filtered.columns:
        values = sorted(filtered[column].dropna().unique().tolist(), key=lambda x: str(x))
        selected = st.sidebar.multiselect(label or column, values, default=values)
        filtered = filtered[filtered[column].isin(selected)]

for col, label in [
    ("Department", "Departamento"),
    ("JobRole", "Puesto"),
    ("Gender", "Género"),
    ("MaritalStatus", "Estado civil"),
    ("OverTime", "Horas extra"),
    ("BusinessTravel", "Viajes de negocio"),
    ("Attrition", "Attrition")
]:
    add_multiselect_filter(col, label)

numeric_filter_cols = [c for c in ["Age", "MonthlyIncome", "YearsAtCompany"] if c in filtered.columns]
for col in numeric_filter_cols:
    min_v, max_v = int(filtered[col].min()), int(filtered[col].max())
    if min_v < max_v:
        lo, hi = st.sidebar.slider(f"Rango de {col}", min_v, max_v, (min_v, max_v))
        filtered = filtered[filtered[col].between(lo, hi)]

if filtered.empty:
    st.warning("No hay registros con los filtros seleccionados.")
    st.stop()

# ---------- Helpers ----------
def has(*cols):
    return all(c in filtered.columns for c in cols)

def safe_rate(series):
    s = series.astype(str).str.lower()
    return (s.isin(["sí", "yes", "1", "true"]).mean() * 100) if len(s) else 0

attrition_col = filtered["Attrition"].astype(str)
leavers = attrition_col.isin(["Sí", "Yes", "yes", "1", "True", "true"]).sum()
total = len(filtered)
active = total - leavers
rate = leavers / total * 100 if total else 0

# ---------- KPIs ----------
st.subheader("Resumen ejecutivo")
k1, k2, k3, k4 = st.columns(4)
k1.metric("Empleados analizados", f"{total:,}")
k2.metric("Tasa de attrition", f"{rate:.1f}%")
k3.metric("Empleados activos", f"{active:,}")
k4.metric("Empleados que salieron", f"{leavers:,}")

st.caption(f"Mostrando {total:,} de {len(df):,} registros después de aplicar los filtros.")

# ---------- Tabs ----------
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📌 Resumen", "👥 Demografía", "💼 Análisis laboral", "🚪 Attrition", "🔗 Correlaciones"
])

with tab1:
    left, right = st.columns(2)
    with left:
        if "Attrition" in filtered.columns:
            counts = filtered["Attrition"].value_counts().rename_axis("Estado").reset_index(name="Empleados")
            fig = px.pie(counts, names="Estado", values="Empleados", hole=.58,
                         title="Distribución de Attrition", color_discrete_sequence=["#16a34a", "#ef4444", "#64748b"])
            fig.update_layout(legend_title_text="", margin=dict(t=55, b=10, l=10, r=10))
            st.plotly_chart(fig, use_container_width=True)
    with right:
        if has("Department", "Attrition"):
            tmp = filtered.groupby(["Department", "Attrition"]).size().reset_index(name="Empleados")
            fig = px.bar(tmp, x="Department", y="Empleados", color="Attrition", barmode="group",
                         title="Empleados por departamento y Attrition",
                         color_discrete_sequence=["#16a34a", "#ef4444"])
            fig.update_layout(xaxis_title="", yaxis_title="Empleados", legend_title="")
            st.plotly_chart(fig, use_container_width=True)

    if has("JobRole", "Attrition"):
        role = filtered.groupby(["JobRole", "Attrition"]).size().reset_index(name="Empleados")
        fig = px.bar(role, x="JobRole", y="Empleados", color="Attrition", barmode="stack",
                     title="Distribución por puesto", color_discrete_sequence=["#16a34a", "#ef4444"])
        fig.update_layout(xaxis_title="", yaxis_title="Empleados", legend_title="")
        st.plotly_chart(fig, use_container_width=True)

with tab2:
    c1, c2 = st.columns(2)
    with c1:
        if "Age" in filtered.columns:
            fig = px.histogram(filtered, x="Age", color="Attrition" if "Attrition" in filtered.columns else None,
                               nbins=20, barmode="overlay", opacity=.78, title="Distribución de edades",
                               color_discrete_sequence=["#16a34a", "#ef4444"])
            fig.update_layout(xaxis_title="Edad", yaxis_title="Número de empleados", legend_title="")
            st.plotly_chart(fig, use_container_width=True)
    with c2:
        if "Gender" in filtered.columns:
            g = filtered["Gender"].value_counts().rename_axis("Género").reset_index(name="Empleados")
            fig = px.pie(g, names="Género", values="Empleados", hole=.45, title="Distribución por género")
            st.plotly_chart(fig, use_container_width=True)

    if has("MaritalStatus", "Attrition"):
        m = filtered.groupby(["MaritalStatus", "Attrition"]).size().reset_index(name="Empleados")
        fig = px.bar(m, x="MaritalStatus", y="Empleados", color="Attrition", barmode="group",
                     title="Estado civil y Attrition", color_discrete_sequence=["#16a34a", "#ef4444"])
        fig.update_layout(xaxis_title="Estado civil", yaxis_title="Empleados", legend_title="")
        st.plotly_chart(fig, use_container_width=True)

with tab3:
    c1, c2 = st.columns(2)
    with c1:
        if "MonthlyIncome" in filtered.columns:
            fig = px.box(filtered, x="Attrition" if "Attrition" in filtered.columns else None,
                         y="MonthlyIncome", color="Attrition" if "Attrition" in filtered.columns else None,
                         title="Salario mensual según Attrition",
                         color_discrete_sequence=["#16a34a", "#ef4444"])
            fig.update_layout(xaxis_title="", yaxis_title="Salario mensual", legend_title="")
            st.plotly_chart(fig, use_container_width=True)
    with c2:
        if "YearsAtCompany" in filtered.columns:
            fig = px.histogram(filtered, x="YearsAtCompany",
                               color="Attrition" if "Attrition" in filtered.columns else None,
                               barmode="overlay", opacity=.75, title="Antigüedad en la empresa",
                               color_discrete_sequence=["#16a34a", "#ef4444"])
            fig.update_layout(xaxis_title="Años en la empresa", yaxis_title="Empleados", legend_title="")
            st.plotly_chart(fig, use_container_width=True)

    if has("JobSatisfaction", "Attrition"):
        sat = filtered.groupby(["JobSatisfaction", "Attrition"]).size().reset_index(name="Empleados")
        fig = px.bar(sat, x="JobSatisfaction", y="Empleados", color="Attrition", barmode="group",
                     title="Satisfacción laboral y Attrition",
                     color_discrete_sequence=["#16a34a", "#ef4444"])
        fig.update_layout(xaxis_title="Nivel de satisfacción (1–4)", yaxis_title="Empleados", legend_title="")
        st.plotly_chart(fig, use_container_width=True)

with tab4:
    st.markdown("### ¿Qué perfiles presentan mayor rotación?")
    categorical = [c for c in ["Department", "JobRole", "OverTime", "BusinessTravel",
                                "MaritalStatus", "Gender", "EducationField"] if c in filtered.columns]
    if categorical:
        selected_col = st.selectbox("Analizar Attrition por:", categorical)
        tmp = filtered.groupby(selected_col).agg(
            Empleados=("Attrition", "size"),
            Salidas=("Attrition", lambda x: x.astype(str).isin(["Sí", "Yes", "yes", "1", "True", "true"]).sum())
        ).reset_index()
        tmp["Tasa de attrition (%)"] = np.where(tmp["Empleados"] > 0, tmp["Salidas"] / tmp["Empleados"] * 100, 0)
        tmp = tmp.sort_values("Tasa de attrition (%)", ascending=False)
        fig = px.bar(tmp, x=selected_col, y="Tasa de attrition (%)", hover_data=["Empleados", "Salidas"],
                     title=f"Tasa de Attrition por {selected_col}", color="Tasa de attrition (%)",
                     color_continuous_scale="Reds")
        fig.update_layout(xaxis_title="", yaxis_title="Attrition (%)", coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(tmp, use_container_width=True, hide_index=True)
    else:
        st.info("No se encontraron variables categóricas para segmentar Attrition.")

    if has("OverTime", "Attrition"):
        ot = filtered.groupby(["OverTime", "Attrition"]).size().reset_index(name="Empleados")
        fig = px.bar(ot, x="OverTime", y="Empleados", color="Attrition", barmode="group",
                     title="Horas extra y rotación", color_discrete_sequence=["#16a34a", "#ef4444"])
        fig.update_layout(xaxis_title="Horas extra", yaxis_title="Empleados", legend_title="")
        st.plotly_chart(fig, use_container_width=True)

with tab5:
    numeric = filtered.select_dtypes(include=np.number)
    if numeric.shape[1] >= 2:
        corr = numeric.corr(numeric_only=True)
        fig = px.imshow(corr, text_auto=".2f", aspect="auto", color_continuous_scale="RdBu_r",
                        zmin=-1, zmax=1, title="Matriz de correlación de variables numéricas")
        fig.update_layout(height=700)
        st.plotly_chart(fig, use_container_width=True)
        if "Attrition" in df.columns:
            st.caption("Nota: Attrition es categórica; no aparece en esta matriz. Se puede codificar aparte si se necesita.")
    else:
        st.info("Se necesitan al menos dos columnas numéricas para calcular correlaciones.")

# ---------- Datos y descarga ----------
st.divider()
with st.expander("🔍 Explorar datos filtrados"):
    st.write("Dimensiones:", filtered.shape)
    st.dataframe(filtered, use_container_width=True, hide_index=True)
    csv = filtered.to_csv(index=False).encode("utf-8")
    st.download_button("Descargar datos filtrados (CSV)", csv, "ibm_hr_datos_filtrados.csv", "text/csv")

with st.expander("ℹ️ Diccionario rápido de variables"):
    st.markdown("""
    - **Attrition:** indica si el empleado abandonó la empresa.
    - **MonthlyIncome:** ingreso mensual.
    - **JobSatisfaction:** nivel de satisfacción laboral (escala 1–4).
    - **YearsAtCompany:** antigüedad en la empresa.
    - **OverTime:** indica si realiza horas extra.
    - **JobRole / Department:** puesto y departamento.
    """)
