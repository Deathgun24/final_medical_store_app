
from flask import Flask, request, jsonify, render_template
import pandas as pd
import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

def get_conn():
    return psycopg2.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        database=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    )

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/api/upload-sarima", methods=["POST"])
def upload_sarima():

    if "file" not in request.files:
        return jsonify({"ok": False, "error": "No file"})

    file = request.files["file"]

    if file.filename.endswith(".csv"):
        df = pd.read_csv(file)
    else:
        df = pd.read_excel(file)

    conn = get_conn()
    cur = conn.cursor()

    sql = '''
    INSERT INTO sarima(
        ceco_comercial,
        codigo_nuevo,
        anio,
        mes_nombre,
        mes_num,
        periodo,
        cantidad
    )
    VALUES (%s,%s,%s,%s,%s,%s,%s)
    '''

    rows = list(df.itertuples(index=False, name=None))

    cur.executemany(sql, rows)

    conn.commit()
    cur.close()
    conn.close()

    return jsonify({
        "ok": True,
        "rows_inserted": len(rows)
    })

if __name__ == "__main__":
    app.run(debug=True)
