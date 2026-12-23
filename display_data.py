import getpass
import os

import psycopg2
from psycopg2.extras import RealDictCursor
from flask import Flask, render_template_string

app = Flask(__name__)

DB_PASSWORD = os.getenv("PGPASSWORD") or getpass.getpass("Database password: ")

HTML_TEMPLATE = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Orders</title>
  <style>
    body { font-family: system-ui, sans-serif; margin: 2rem; color: #1f2937; }
    table { border-collapse: collapse; width: 100%; max-width: 900px; }
    th, td { border: 1px solid #d1d5db; padding: 0.6rem 0.8rem; text-align: left; }
    th { background: #f3f4f6; }
    tr:nth-child(even) { background: #f9fafb; }
    .num { text-align: right; font-variant-numeric: tabular-nums; }
  </style>
</head>
<body>
  <h1>Orders ({{ rows|length }})</h1>
  {% if error %}
    <p style="color: #b91c1c;">Error loading orders: {{ error }}</p>
  {% else %}
    <table>
      <thead>
        <tr>
          <th>ID</th>
          <th>Customer Email</th>
          <th>Status</th>
          <th class="num">Order Total</th>
        </tr>
      </thead>
      <tbody>
        {% for row in rows %}
        <tr>
          <td>{{ row.id }}</td>
          <td>{{ row.customer_email }}</td>
          <td>{{ row.status }}</td>
          <td class="num">{{ row.order_total }}</td>
        </tr>
        {% else %}
        <tr><td colspan="4">No orders found.</td></tr>
        {% endfor %}
      </tbody>
    </table>
  {% endif %}
</body>
</html>
"""


def fetch_orders():
    connection = None
    try:
        connection = psycopg2.connect(
            host=os.getenv("PGHOST", "localhost"),
            database=os.getenv("PGDATABASE", "rohit_db"),
            user=os.getenv("PGUSER", "rohit"),
            password="password",
        )
        with connection.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(
                """
                SELECT id, customer_email, status, order_total
                FROM orders
                ORDER BY id DESC
                LIMIT 200
                """
            )
            return cursor.fetchall()
    finally:
        if connection is not None:
            connection.close()


@app.route("/")
def index():
    try:
        rows = fetch_orders()
        return render_template_string(HTML_TEMPLATE, rows=rows, error=None)
    except psycopg2.Error as exc:
        return render_template_string(HTML_TEMPLATE, rows=[], error=str(exc)), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
