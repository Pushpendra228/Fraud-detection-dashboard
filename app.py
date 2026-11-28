import os
import pandas as pd
from flask import Flask, render_template, request, redirect, Response
from database import create_table, add_transaction, get_connection, delete_transaction, update_transaction

app = Flask(__name__)
create_table()
# CSV file ka correct path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(BASE_DIR, "transactions.csv")


def get_dashboard_data():

    conn = get_connection()

    df = pd.read_sql_query(
        "SELECT * FROM transactions",
        conn
    )

    conn.close()

    # Basic statistics
    total = len(df)
    fraud = int(df["is_fraud"].sum())
    legitimate = total - fraud

    # Basic statistics
    total = len(df)
    fraud = int(df["is_fraud"].sum())
    legitimate = total - fraud

    fraud_rate = round((fraud / total) * 100, 2) if total else 0

    # Pie chart data
    pie_labels = ["Fraud", "Legitimate"]
    pie_values = [fraud, legitimate]

    # Line chart data
    daily = df.groupby("date").agg(
        total_transactions=("transaction_id", "count"),
        fraud_count=("is_fraud", "sum")
    ).reset_index()

    line_labels = daily["date"].tolist()
    line_values = daily["total_transactions"].tolist()
    fraud_line = daily["fraud_count"].tolist()

    # Bar chart data
    category_data = df.groupby("category")["amount"].sum()

    bar_labels = category_data.index.tolist()
    bar_values = category_data.values.tolist()

    # Recent transactions
    recent = df.sort_values(
        "transaction_id", ascending=False
    ).head(10).to_dict(orient="records")

    return {
        "total": total,
        "fraud": fraud,
        "legitimate": legitimate,
        "fraud_rate": fraud_rate,
        "pie_labels": pie_labels,
        "pie_values": pie_values,
        "line_labels": line_labels,
        "line_values": line_values,
        "fraud_line": fraud_line,
        "bar_labels": bar_labels,
        "bar_values": bar_values,
        "recent": recent
    }




@app.route("/")
def home():
    page = request.args.get("page", 1, type=int)
    per_page = 5

    conn = get_connection()

    total_transactions = conn.execute(
        "SELECT COUNT(*) FROM transactions"
    ).fetchone()[0]

    total_pages = (total_transactions + per_page - 1) // per_page

    transactions = conn.execute(
        """
        SELECT * FROM transactions
        ORDER BY transaction_id DESC
        LIMIT ? OFFSET ?
        """,
        (per_page, (page - 1) * per_page)
    ).fetchall()

    conn.close()

    data = get_dashboard_data()
    data["recent"] = [
        {
            "transaction_id": row[0],
            "date": row[1],
            "category": row[2],
            "amount": row[3],
            "is_fraud": row[4]
        }
        for row in transactions
    ]

    return render_template(
        "index.html",
        data=data,
        page=page,
        total_pages=total_pages
    )


@app.route("/add-transaction", methods=["GET", "POST"])
def add_transaction_page():

    if request.method == "POST":
        date = request.form["date"]
        category = request.form["category"]
        amount = float(request.form["amount"])
        is_fraud = int(request.form["is_fraud"])

        add_transaction(date, category, amount, is_fraud)

        return redirect("/")

    return render_template("add_transaction.html")

@app.route("/delete-transaction/<int:transaction_id>", methods=["POST"])
def delete_transaction_page(transaction_id):
    delete_transaction(transaction_id)
    return redirect("/")


@app.route("/edit-transaction/<int:transaction_id>", methods=["GET", "POST"])
def edit_transaction_page(transaction_id):

    conn = get_connection()

    transaction = conn.execute(
        "SELECT * FROM transactions WHERE transaction_id = ?",
        (transaction_id,)
    ).fetchone()

    conn.close()

    if transaction is None:
        return redirect("/")

    if request.method == "POST":
        date = request.form["date"]
        category = request.form["category"]
        amount = float(request.form["amount"])
        is_fraud = int(request.form["is_fraud"])

        update_transaction(
            transaction_id, date, category, amount, is_fraud
        )

        return redirect("/")

    return render_template(
        "edit_transaction.html",
        transaction=transaction
    )

@app.route("/export-csv")
def export_csv():

    conn = get_connection()

    df = pd.read_sql_query(
        "SELECT * FROM transactions",
        conn
    )

    conn.close()

    csv_data = df.to_csv(index=False)

    return Response(
        csv_data,
        mimetype="text/csv",
        headers={
            "Content-Disposition": "attachment; filename=transactions.csv"
        }
    )

if __name__ == "__main__":
   app.run(host="0.0.0.0", port=5001, debug=True)