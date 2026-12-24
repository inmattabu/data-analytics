import getpass
import os

import psycopg2
from psycopg2.extras import RealDictCursor
from flask import Flask, render_template_string, request

app = Flask(__name__)
PGPASSWORD="password"
DB_PASSWORD = os.getenv("PGPASSWORD") or getpass.getpass("Database password: ")

HTML_TEMPLATE = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Orders Dashboard</title>
  <style>
    :root {
      --bg: #f4f6f9;
      --card: #ffffff;
      --text: #111827;
      --muted: #6b7280;
      --border: #e5e7eb;
      --accent: #2563eb;
    }
    * { box-sizing: border-box; }
    body {
      font-family: system-ui, -apple-system, sans-serif;
      margin: 0;
      padding: 2rem;
      background: var(--bg);
      color: var(--text);
    }
    .container { max-width: 1120px; margin: 0 auto; }
    header { display: flex; flex-wrap: wrap; justify-content: space-between; gap: 1rem; margin-bottom: 1.5rem; }
    h1 { margin: 0; font-size: 1.6rem; }
    .subtitle { color: var(--muted); font-size: 0.9rem; margin-top: 0.25rem; }

    .kpis {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
      gap: 1rem;
      margin-bottom: 1.5rem;
    }
    .card {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 1.1rem 1.25rem;
    }
    .kpi-label { font-size: 0.8rem; text-transform: uppercase; letter-spacing: 0.04em; color: var(--muted); }
    .kpi-value { font-size: 1.65rem; font-weight: 700; margin-top: 0.35rem; font-variant-numeric: tabular-nums; }

    .grid-2 {
      display: grid;
      grid-template-columns: 1fr 2fr;
      gap: 1rem;
      margin-bottom: 1.5rem;
    }
    @media (max-width: 820px) { .grid-2 { grid-template-columns: 1fr; } }

    .bar-row { margin-bottom: 0.85rem; }
    .bar-meta { display: flex; justify-content: space-between; font-size: 0.9rem; margin-bottom: 0.3rem; }
    .bar-track { height: 10px; background: #e5e7eb; border-radius: 999px; overflow: hidden; }
    .bar-fill { height: 100%; background: var(--accent); border-radius: 999px; }

    .filters { display: flex; flex-wrap: wrap; gap: 0.6rem; align-items: center; }
    input, select, button, a.btn {
      font: inherit;
      padding: 0.5rem 0.75rem;
      border-radius: 8px;
      border: 1px solid var(--border);
      background: var(--card);
      color: var(--text);
      text-decoration: none;
    }
    button { background: var(--accent); color: #fff; border-color: var(--accent); cursor: pointer; }

    table { width: 100%; border-collapse: collapse; }
    th, td { border-bottom: 1px solid var(--border); padding: 0.65rem 0.8rem; text-align: left; }
    th { font-size: 0.82rem; text-transform: uppercase; color: var(--muted); background: #f9fafb; }
    .num { text-align: right; font-variant-numeric: tabular-nums; }
    .badge {
      display: inline-block;
      padding: 0.2rem 0.55rem;
      border-radius: 999px;
      font-size: 0.78rem;
      font-weight: 600;
      background: #eff6ff;
      color: #1d4ed8;
    }
    .error { color: #b91c1c; background: #fef2f2; border: 1px solid #fecaca; padding: 1rem; border-radius: 8px; }
  </style>
</head>
<body>
  <div class="container">
    <header>
      <div>
        <h1>Orders Dashboard</h1>
        <div class="subtitle">Live summary from PostgreSQL <code>orders</code></div>
      </div>
      <form class="filters" method="get" action="/">
        <input type="search" name="q" value="{{ q }}" placeholder="Search email...">
        <select name="status">
          <option value="">All statuses</option>
          {% for s in statuses %}
            <option value="{{ s }}" {% if s == status_filter %}selected{% endif %}>{{ s }}</option>
          {% endfor %}
        </select>
        <button type="submit">Apply</button>
        {% if q or status_filter %}
          <a class="btn" href="/">Reset</a>
        {% endif %}
      </form>
    </header>

    {% if error %}
      <div class="error">Error loading dashboard: {{ error }}</div>
    {% else %}
      <section class="kpis">
        <div class="card">
          <div class="kpi-label">Total Orders</div>
          <div class="kpi-value">{{ kpis.total_orders }}</div>
        </div>
        <div class="card">
          <div class="kpi-label">Total Revenue</div>
          <div class="kpi-value">${{ "%.2f"|format(kpis.total_revenue) }}</div>
        </div>
        <div class="card">
          <div class="kpi-label">Average Order</div>
          <div class="kpi-value">${{ "%.2f"|format(kpis.avg_order) }}</div>
        </div>
        <div class="card">
          <div class="kpi-label">Unique Customers</div>
          <div class="kpi-value">{{ kpis.unique_customers }}</div>
        </div>
      </section>

      <section class="grid-2">
        <div class="card">
          <h2 style="margin-top:0; font-size:1.05rem;">Orders by Status</h2>
          {% for item in status_breakdown %}
            <div class="bar-row">
              <div class="bar-meta">
                <span><strong>{{ item.status }}</strong> ({{ item.cnt }})</span>
                <span class="num">${{ "%.2f"|format(item.revenue) }}</span>
              </div>
              <div class="bar-track">
                <div class="bar-fill" style="width: {{ item.pct }}%;"></div>
              </div>
            </div>
          {% else %}
            <div class="subtitle">No status data available.</div>
          {% endfor %}
        </div>

        <div class="card" style="overflow-x:auto;">
          <h2 style="margin-top:0; font-size:1.05rem;">Recent Orders ({{ rows|length }})</h2>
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
                <td><span class="badge">{{ row.status }}</span></td>
                <td class="num">${{ "%.2f"|format(row.order_total) }}</td>
              </tr>
              {% else %}
              <tr><td colspan="4">No matching orders found.</td></tr>
              {% endfor %}
            </tbody>
          </table>
        </div>
      </section>
    {% endif %}
  </div>
</body>
</html>
"""


def build_where_clause(status_filter, query):
    clauses = []
    params = []
    if status_filter:
        clauses.append("status = %s")
        params.append(status_filter)
    if query:
        clauses.append("customer_email ILIKE %s")
        params.append(f"%{query}%")
    where_sql = ("WHERE " + " AND ".join(clauses)) if clauses else ""
    return where_sql, params


def fetch_dashboard_data(status_filter="", query=""):
    where_sql, params = build_where_clause(status_filter, query)
    connection = None
    try:
        connection = psycopg2.connect(
            host=os.getenv("PGHOST", "localhost"),
            database=os.getenv("PGDATABASE", "rohit_db"),
            user=os.getenv("PGUSER", "rohit"),
            password=DB_PASSWORD,
        )
        with connection.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute("SELECT DISTINCT status FROM orders ORDER BY status")
            statuses = [r["status"] for r in cursor.fetchall()]
#     This is Query#2 This will get Total of Orders, Revendue and Average of the Order along with Unique Customers.
            cursor.execute(
                f"""
                SELECT
                    COUNT(*)::int AS total_orders,
                    COALESCE(SUM(order_total), 0) AS total_revenue,
                    COALESCE(AVG(order_total), 0) AS avg_order,
                    COUNT(DISTINCT customer_email)::int AS unique_customers
                FROM orders
                {where_sql}
                """,
                params,
            )
            kpis = cursor.fetchone()
#     This is Query#3 gets status by group and order by count.
            cursor.execute(
                f"""
                SELECT
                    status,
                    COUNT(*)::int AS cnt,
                    COALESCE(SUM(order_total), 0) AS revenue
                FROM orders
                {where_sql}
                GROUP BY status
                ORDER BY cnt DESC, status ASC
                """,
                params,
            )
            breakdown_raw = cursor.fetchall()
            max_cnt = max((r["cnt"] for r in breakdown_raw), default=1) or 1
            status_breakdown = [
                {
                    "status": r["status"],
                    "cnt": r["cnt"],
                    "revenue": r["revenue"],
                    "pct": round((r["cnt"] / max_cnt) * 100, 1),
                }
                for r in breakdown_raw
            ]
#     This is Query#1
            cursor.execute(
                f"""
                SELECT id, customer_email, status, order_total
                FROM orders
                {where_sql}
                ORDER BY id DESC
                LIMIT 200
                """,
                params,
            )
            rows = cursor.fetchall()

        return statuses, kpis, status_breakdown, rows
    finally:
        if connection is not None:
            connection.close()


@app.route("/")
def dashboard():
    status_filter = (request.args.get("status") or "").strip()
    query = (request.args.get("q") or "").strip()
    try:
        statuses, kpis, status_breakdown, rows = fetch_dashboard_data(status_filter, query)
        return render_template_string(
            HTML_TEMPLATE,
            statuses=statuses,
            status_filter=status_filter,
            q=query,
            kpis=kpis,
            status_breakdown=status_breakdown,
            rows=rows,
            error=None,
        )
    except psycopg2.Error as exc:
        return (
            render_template_string(
                HTML_TEMPLATE,
                statuses=[],
                status_filter=status_filter,
                q=query,
                kpis={
                    "total_orders": 0,
                    "total_revenue": 0,
                    "avg_order": 0,
                    "unique_customers": 0,
                },
                status_breakdown=[],
                rows=[],
                error=str(exc),
            ),
            500,
        )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
