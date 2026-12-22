# data-analytics

I have a pgsql table called orders, I need a python script that takes input values from user and insert into the table. The login credentials for the database are:  psql -h 118.39.7.90 -U rohit -d rohit_db -P password


\d orders
                                         Table "public.orders"
     Column     |           Type           | Collation | Nullable |              Default
----------------+--------------------------+-----------+----------+------------------------------------
 id             | bigint                   |           | not null | nextval('orders_id_seq'::regclass)
 customer_email | text                     |           | not null |
 status         | text                     |           | not null |
 order_total    | numeric(10,2)            |           | not null |
 created_at     | timestamp with time zone |           | not null | now()
