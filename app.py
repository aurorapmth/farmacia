import os
from flask import Flask, render_template, request, redirect, session, url_for
import pandas as pd

app = Flask(__name__)
app.secret_key = "clave_super_secreta"

# Usuarios de ejemplo
USUARIOS = {"farmamedico": "212290", "user": "abcd"}

# Cargar CSV y limpiar columna Precio Unit
df = pd.read_csv("Datos.csv", encoding="latin1")
df["Precio Unit"] = (
    df["Precio Unit"]
    .astype(str)
    .str.replace("S/.", "", regex=False)
    .str.replace("$", "", regex=False)
    .str.replace(",", ".", regex=False)
    .str.strip()
)
df["Precio Unit"] = pd.to_numeric(df["Precio Unit"], errors='coerce')



# Login
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        usuario = request.form.get("usuario")
        clave = request.form.get("clave")
        if USUARIOS.get(usuario) == clave:
            session["usuario"] = usuario
            return redirect("/vista")
        else:
            return render_template("login.html", error="Usuario o contraseña incorrectos")
    return render_template("login.html", error=None)


# Logout
@app.route('/logout', methods=['POST'])
def logout():
    session.clear()  # Limpiar sesión
    return redirect(url_for('login'))  # Redirigir a la página de login


# Vista de productos
@app.route("/vista", methods=["GET", "POST"])
def vista():
    if "usuario" not in session:
        return redirect("/")

    resultado = pd.DataFrame()
    reporte_texto = ""
    texto_busqueda = ""
    orden = None  # "mayor" o "menor"


    if request.method == "POST":
        texto_busqueda = request.form.get("buscar", "").strip()
        orden = request.form.get("orden", "")

        # Filtrar por producto buscado
        if texto_busqueda:
            resultado = df[df["Nombre de producto"].str.lower().str.contains(texto_busqueda.lower(), na=False)]

            # Ordenar si se pide
            if orden == "mayor":
                resultado = resultado.sort_values("Precio Unit", ascending=False)
            elif orden == "menor":
                resultado = resultado.sort_values("Precio Unit", ascending=True)

            total_farmacias = resultado["FarmaciaBotica"].nunique()
            total_farmacias = f"{total_farmacias:,}" 
            reporte_texto = f"Este producto se encuentra en {total_farmacias} farmacias."

        else:
            # Limpiar búsqueda
            resultado = pd.DataFrame()
            reporte_texto = ""


            
            

    return render_template(
    "vista.html",
    tabla=resultado.to_dict(orient="records"),
    reporte=reporte_texto,
    buscar=texto_busqueda
)



if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 5000)))