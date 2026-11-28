import pandas as pd
import streamlit as st

st.title("Limpieza de Datos")
ruta="https://raw.githubusercontent.com/VMjavier/claseAnalisisDatos/refs/heads/main/veterinaria_colombia.csv"

df = pd.read_csv(ruta)
st.write(df)

st.write(df.info())