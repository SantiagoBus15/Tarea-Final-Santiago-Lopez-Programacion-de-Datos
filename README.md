# IBM HR Analytics – Dashboard interactivo

## Descripción del proyecto

Este proyecto presenta un dashboard interactivo desarrollado
en Python y Streamlit para comunicar los resultados del
análisis exploratorio realizado en la Tarea 3.

La aplicación permite explorar las características laborales,
los ingresos mensuales y la rotación de empleados mediante
filtros, métricas y visualizaciones dirigidas a una audiencia
no técnica.

## Dataset utilizado

IBM HR Analytics Employee Attrition & Performance.

- Registros: 1.470.
- Variables originales: 35.
- Fuente: IBM Data Scientists - Kaggle.
- Tipo de datos: simulados.

[Dataset original](https://www.kaggle.com/datasets/pavansubhasht/ibm-hr-analytics-attrition-dataset)

## Dashboard

![Dashboard interactivo](dashboard.png)

## Dashboard publicado

## Dashboard publicado

[Acceder al dashboard en Streamlit Community Cloud](https://tarea-final-santiago-lopez-programacion-de-datos-hudxz7px9vsbw.streamlit.app/)

## Principales hallazgos

- El porcentaje de rotación corresponde al 16,12 %.
- El ingreso mensual promedio es de 6.502,93.
- Los empleados que se retiran presentan menores ingresos
  promedio que quienes permanecen.
- Existe una asociación positiva entre el nivel del cargo
  y el ingreso mensual.
- Las asociaciones identificadas no implican causalidad.

## Estructura del proyecto

- app.py: versión inicial del dashboard.
- app1.py: resultado del prompt específico.
- app2.py: resultado del prompt vago.
- app_final.py: versión definitiva del dashboard.
- dataset.csv: conjunto de datos.
- requirements.txt: dependencias del proyecto.
- dashboard.png: evidencia del funcionamiento.

## Instalación

Instalar las dependencias:

    python -m pip install -r requirements.txt

## Ejecución local

Ejecutar el siguiente comando:

    python -m streamlit run app_final.py

Abrir en el navegador:

http://localhost:8501

## Autor

Santiago Andrés López Bustos

Grupo: 2204

Curso: Programación para el análisis de datos

Especialización en Ciencia de Datos y Analítica

Universidad Nacional Abierta y a Distancia - UNAD

Diciembre de 2026

---
title: Tarea Final Santiago Lopez
emoji: 📊
colorFrom: blue
colorTo: indigo
sdk: docker
app_port: 7860
pinned: false
---
