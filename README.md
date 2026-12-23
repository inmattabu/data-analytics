# data-analytics

This repository is used to create a back-end data using PGSQL database for simple Orders tables.
A script will assist to read a csv file with columns, Customer Email, Status, Order Total and inserts into the database. The script name is "insert_order.py".
Another script called display_data.py will read the data and display on the web-page using Flask app.

# Objectives

Demo students on how data is organized in the back-end and retrieved programmatically and displayed and also analyzed in a dashboard and reports.

# Database Details

Login credentials for the database are:  psql -h localhost -U rohit -d rohit_db -P password

\d orders
                                         Table "public.orders"
     Column     |           Type           | Collation | Nullable |              Default
----------------+--------------------------+-----------+----------+------------------------------------
 id             | bigint                   |           | not null | nextval('orders_id_seq'::regclass)
 customer_email | text                     |           | not null |
 status         | text                     |           | not null |
 order_total    | numeric(10,2)            |           | not null |
 created_at     | timestamp with time zone |           | not null | now()
