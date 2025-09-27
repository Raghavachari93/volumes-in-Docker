from flask import Flask, jsonify
import os
import time
import psycopg2

app = Flask(__name__)

DATA_FILE = "/app/data/test.txt"       # stored in named volume "uploads"
HOST_FILE = "/app/hostdata/host.txt"   # stored in host bind-mount folder

# Postgres connection details from env
PG_HOST = os.getenv("POSTGRES_HOST", "db")
PG_PORT = int(os.getenv("POSTGRES_PORT", 5432))
PG_DB = os.getenv("POSTGRES_DB", "demo_db")
PG_USER = os.getenv("POSTGRES_USER", "demo")
PG_PASS = os.getenv("POSTGRES_PASSWORD", "demo")

def pg_connect_and_insert():
    try:
        conn = psycopg2.connect(host=PG_HOST, port=PG_PORT, dbname=PG_DB,
                                user=PG_USER, password=PG_PASS, connect_timeout=5)
        cur = conn.cursor()
        cur.execute("CREATE TABLE IF NOT EXISTS hits (id serial PRIMARY KEY, ts TIMESTAMP)")
        cur.execute("INSERT INTO hits (ts) VALUES (now())")
        conn.commit()
        cur.execute("SELECT COUNT(*) FROM hits")
        count = cur.fetchone()[0]
        cur.close()
        conn.close()
        return int(count)
    except Exception as e:
        return {"error": str(e)}

@app.route("/write")
def write_file():
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    with open(DATA_FILE, "a") as f:
        f.write(f"timestamp: {time.time()}\n")
    return jsonify(status="ok", path=DATA_FILE)

@app.route("/read")
def read_file():
    try:
        with open(DATA_FILE, "r") as f:
            content = f.read()
        return jsonify(status="ok", content=content)
    except FileNotFoundError:
        return jsonify(status="missing", message="no file yet"), 404

@app.route("/write-host")
def write_host_file():
    os.makedirs(os.path.dirname(HOST_FILE), exist_ok=True)
    with open(HOST_FILE, "a") as f:
        f.write(f"host-ts: {time.time()}\n")
    return jsonify(status="ok", path=HOST_FILE)

@app.route("/pg")
def pg_endpoint():
    res = pg_connect_and_insert()
    return jsonify(result=res)

@app.route("/")
def index():
    return jsonify(message="Volumes demo running", endpoints=["/write","/read","/write-host","/pg"])

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

