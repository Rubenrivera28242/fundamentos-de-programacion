# ======================================================================
# Práctica de limpieza de datos con Pandas (clase del 12 de noviembre)
# Conjunto de datos: veterinaria_colombia.csv
# Ejecutar por bloques y comparar cada resultado con el Colab de la clase
# ======================================================================
import pandas as pd


def separador(titulo):
    print("=" * 70)
    print(titulo)
    print("=" * 70)


# ----------------------------------------------------------------------
separador("🐾 1. Cargar el conjunto de datos sucio")
# Para la práctica se usa la ruta del profesor.
# Para el proyecto, cambiar por la ruta RAW de su propio repositorio en GitHub.
ruta = "https://raw.githubusercontent.com/VMjavier/claseAnalisisDatos/refs/heads/main/veterinaria_colombia.csv"
df = pd.read_csv(ruta)
print(df.head())
print(df.info())

# ----------------------------------------------------------------------
separador("🧹 2. Limpieza de nombres de columnas")
print(df.columns)
df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")
print(df.columns)

df.rename(columns={"nombre": "nombre_mascota"}, inplace=True)
print(df.columns)

# ----------------------------------------------------------------------
separador("✂️ 3. Eliminar filas o columnas completamente vacías")
df.dropna(how="all", inplace=True)            # filas totalmente vacías
df.dropna(axis=1, how="all", inplace=True)    # columnas totalmente vacías
df.drop(columns=["nombre_mascota"], inplace=True)  # columna que no se usa
print(df.columns)

# ----------------------------------------------------------------------
separador("🔢 4. Limpiar columnas con números y letras mezclados")
# Deja solo el número: "3 años" -> "3", "12.5kg" -> "12.5", "38.5°C" -> "38.5"
print(df.head(3))
columnas_numericas = ["edad", "peso_kg", "temperatura_c",
                      "frec_cardiaca", "frec_respiratoria", "costo_consulta"]
for col in columnas_numericas:
    df[col] = df[col].astype(str).str.extract(r"(\d+\.?\d*)", expand=False)
print(df.head(3))

# ----------------------------------------------------------------------
separador("🎯 5. Convertir variables a int o float")
print(df.info())
for col in columnas_numericas:
    df[col] = pd.to_numeric(df[col], errors="coerce")
print(df.info())
print(df.head())

# ----------------------------------------------------------------------
separador("♻️ 6. Quitar duplicados")
df.drop_duplicates(inplace=True)
print(df.shape)

# ----------------------------------------------------------------------
separador("🕳️ 7. Datos nulos")
print(df.isnull().sum())

# ----------------------------------------------------------------------
separador("🧩 8. Rellenar valores faltantes tipo object (texto)")
df["raza"] = df["raza"].fillna("No registra")
df["especie"] = df["especie"].fillna("Sin especie")
df["id_mascota"] = df["id_mascota"].fillna("Sin ID")
print(df.isnull().sum())

# ----------------------------------------------------------------------
separador("🧩 9. Rellenar valores faltantes numéricos")
# Se rellena con la mediana de cada columna.
# Revisar en el Colab qué técnica usó el profesor en esta parte y usar la misma.
for col in columnas_numericas:
    df[col] = df[col].fillna(df[col].median())
print(df.isnull().sum())   # debe quedar todo en 0

# ----------------------------------------------------------------------
separador("💾 10. Exportar el dataset limpio (Excel y CSV)")
# Para Excel se necesita openpyxl:  pip install openpyxl
df.to_excel("mascotas_limpio.xlsx", index=False)
df.to_csv("mascotas_limpio.csv", index=False)
print("Archivos exportados: mascotas_limpio.xlsx y mascotas_limpio.csv")

# ----------------------------------------------------------------------
separador("🔎 11. Filtros y consultas con los datos limpios")
# Después de subir mascotas_limpio.csv a GitHub, cargar desde la ruta RAW del repositorio.
df = pd.read_csv("mascotas_limpio.csv")
print(df.head())

print(df["raza"].unique())

# Intervalo numérico: frecuencia cardiaca entre 100 y 120
print(df[df["frec_cardiaca"].between(100, 120)])
print(df[["raza", "especie", "peso_kg"]][df["frec_cardiaca"].between(100, 120)])

print(df["especie"].value_counts())

resultado = (
    df[["especie", "raza"]]
    .drop_duplicates()
    .sort_values(["especie", "raza"])
    .reset_index(drop=True)
)
print(resultado)

separador("✅ Fin de la práctica")
