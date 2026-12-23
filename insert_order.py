import argparse
import csv
import os
from decimal import Decimal, InvalidOperation
import psycopg2

def parse_order_row(row, line_num):
    customer_email = (row.get("customer_email") or "").strip()
    if not customer_email:
        raise ValueError(f"Row {line_num}: customer_email is required.")

    status = (row.get("status") or "").strip()
    if not status:
        raise ValueError(f"Row {line_num}: status is required.")

    raw_total = (row.get("order_total") or "").strip()
    try:
        order_total = Decimal(raw_total)
    except InvalidOperation as exc:
        raise ValueError(f"Row {line_num}: order_total must be a valid decimal.") from exc

    if not order_total.is_finite():
        raise ValueError(f"Row {line_num}: order_total must be a finite number.")

    if order_total.as_tuple().exponent < -2:
        raise ValueError(f"Row {line_num}: order_total cannot have more than 2 decimal places.")

    return customer_email, status, order_total

def load_orders_from_csv(csv_path):
    orders = []
    with open(csv_path, mode="r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        expected_fields = {"customer_email", "status", "order_total"}
        if not reader.fieldnames or not expected_fields.issubset(set(reader.fieldnames)):
            raise ValueError(
                f"CSV must contain headers: customer_email, status, order_total "
                f"(found: {reader.fieldnames})"
            )

        for line_num, row in enumerate(reader, start=2):
            # Skip completely blank lines
            if not any((v or "").strip() for v in row.values()):
                continue
            orders.append(parse_order_row(row, line_num))

    return orders

def insert_orders(orders):
    if not orders:
        return []

    connection = None
    inserted_ids = []
    try:
        connection = psycopg2.connect(
            host=os.getenv("PGHOST", "localhost"),
            database=os.getenv("PGDATABASE", "rohit_db"),
            user=os.getenv("PGUSER", "rohit"),
            password=os.getenv("PGPASSWORD", "password"),
        )

        with connection:
            with connection.cursor() as cursor:
                # Serialize concurrent inserts while reading MAX(id)
                cursor.execute("LOCK TABLE orders IN EXCLUSIVE MODE")
                cursor.execute("SELECT COALESCE(MAX(id), 0) FROM orders")
                next_id = cursor.fetchone()[0]

                for customer_email, status, order_total in orders:
                    next_id += 1
                    cursor.execute(
                        """
                        INSERT INTO orders (id, customer_email, status, order_total)
                        VALUES (%s, %s, %s, %s)
                        RETURNING id
                        """,
                        (next_id, customer_email, status, order_total),
                    )
                    inserted_ids.append(cursor.fetchone()[0])
        return inserted_ids
    finally:
        if connection is not None:
            connection.close()

def parse_args():
    parser = argparse.ArgumentParser(description="Import orders from a CSV into PostgreSQL.")
    parser.add_argument("csv_file", help="Path to the CSV file containing orders.")
    return parser.parse_args()

def main():
    args = parse_args()
    try:
        orders = load_orders_from_csv(args.csv_file)
        if not orders:
            print("No orders found in CSV.")
            return

        order_ids = insert_orders(orders)
        for order_id, (email, status, total) in zip(order_ids, orders):
            print(f"Order inserted successfully. Order ID: {order_id} ({email}, {status}, {total})")
    except (OSError, ValueError, psycopg2.Error) as exc:
        print(f"Error: {exc}")

if __name__ == "__main__":
    main()
