import pandas as pd
import streamlit as st
st.title("limpieza de datos")
st.write("Esta aplicacion permite limpieza y procesar datos.")

ruta = "https://github.com/marianaperezvelez22-spec/fundamentos-de-programaci-n-/raw/refs/heads/main/Data_prueba.csv"
df = pd.read_csv(ruta)
df.head()
df.info()
print(df.head())
st.dataframe(df.head())
