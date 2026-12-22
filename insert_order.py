import getpass
import os
from decimal import Decimal, InvalidOperation

import psycopg2


def prompt_for_order():
    customer_email = input("Customer email: ").strip()
    if not customer_email:
        raise ValueError("Customer email is required.")

    status = input("Order status: ").strip()
    if not status:
        raise ValueError("Order status is required.")

    try:
        order_total = Decimal(input("Order total: ").strip())
    except InvalidOperation as exc:
        raise ValueError("Order total must be a valid decimal.") from exc

    if not order_total.is_finite():
        raise ValueError("Order total must be a finite number.")

    if order_total.as_tuple().exponent < -2:
        raise ValueError("Order total cannot have more than 2 decimal places.")

    return customer_email, status, order_total


def insert_order(customer_email, status, order_total):
    connection = psycopg2.connect(
        host=os.getenv("PGHOST", "118.39.7.90"),
        database=os.getenv("PGDATABASE", "rohit_db"),
        user=os.getenv("PGUSER", "rohit"),
        password=os.getenv("PGPASSWORD") or getpass.getpass("Database password: "),
    )

    try:
        with connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO orders (customer_email, status, order_total)
                    VALUES (%s, %s, %s)
                    RETURNING id
                    """,
                    (customer_email, status, order_total),
                )
                order_id = cursor.fetchone()[0]
        return order_id
    finally:
        connection.close()


def main():
    try:
        customer_email, status, order_total = prompt_for_order()
        order_id = insert_order(customer_email, status, order_total)
        print(f"Order inserted successfully. Order ID: {order_id}")
    except (ValueError, psycopg2.Error) as exc:
        print(f"Error: {exc}")


if __name__ == "__main__":
    main()