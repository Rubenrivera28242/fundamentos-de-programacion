import streamlit as st

# Ejecutar en la terminal (con el entorno .venv activado):
#   streamlit run main.py

st.title("🐶 Título General del tema")

st.header("⚡ Título 1 del tema.")
st.write("Un párrafo de ejemplo...")

st.subheader("Subtítulo 1 del tema.")
st.write("Un párrafo de ejemplo...")

# pestañas internas
tab1, tab2 = st.tabs(["Pestaña 1", "Pestaña 2"])

with tab1:
    st.subheader("Título de la Pestaña 1")
    st.write("🍃 Un párrafo de ejemplo...")

with tab2:
    st.subheader("Título de la Pestaña 2")
    st.write("🔶 Un párrafo de ejemplo para la otra pestaña...")

st.header("⚡ Título 2 del tema.")
st.write("Un párrafo de ejemplo...")

st.subheader("Subtítulo 2 del tema.")
st.write("Un párrafo de ejemplo...")
