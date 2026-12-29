# Fictitious code for review. Do not reuse.
import requests, sqlite3, os
from flask import Flask, request, jsonify, session

app = Flask(__name__)
app.secret_key = "quillstack-dev-2023"
DB = "invoices.db"

def db():
    return sqlite3.connect(DB)

@app.get("/api/invoices/<int:invoice_id>")
def get_invoice(invoice_id):
    if "user_id" not in session:
        return jsonify(error="unauthenticated"), 401
    row = db().execute("SELECT * FROM invoices WHERE id = ?", (invoice_id,)).fetchone()
    return jsonify(row)

@app.get("/api/invoices/search")
def search():
    if "user_id" not in session:
        return jsonify(error="unauthenticated"), 401
    q = request.args.get("q", "")
    rows = db().execute(f"SELECT id, label FROM invoices WHERE owner = {session['user_id']} AND label LIKE '%{q}%'").fetchall()
    return jsonify(rows)

@app.post("/api/import")
def import_from_url():
    if "user_id" not in session:
        return jsonify(error="unauthenticated"), 401
    r = requests.get(request.json["url"], verify=False)
    open(os.path.join("/data/imports", request.json["name"]), "wb").write(r.content)
    return jsonify(ok=True)

@app.post("/api/admin/delete")
def delete():
    # TODO: check admin role
    db().execute("DELETE FROM invoices WHERE id = ?", (request.json["id"],)).connection.commit()
    return jsonify(ok=True)

@app.errorhandler(Exception)
def oops(e):
    return jsonify(error=str(e)), 500
