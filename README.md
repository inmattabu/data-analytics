# Data Analytics  (pgsql and Python)

This repository **https://github.com/inmattabu/data-analytics** is used to create a back-end data using PGSQL database for simple Orders tables.
A script will assist to read a csv file with columns, Customer Email, Status, Order Total and inserts into the database. The script name is "insert_order.py".
Another script called display_data.py will read the data and display on the web-page using Flask app.

# Objectives

Demo students on how data is organized in the back-end and retrieved programmatically and displayed and also analyzed in a dashboard and reports.

# Database Details

Login credentials for the database are:  psql -h localhost -U rohit -d rohit_db -P password

--Orders table:
     Columns:  **id, customer_email, status, order_total, created_at**

ID which is bigint is automatically calculated by the script. Created_At value is now() time is used.     

****Preview:
<img width="942" height="1002" alt="image" src="https://github.com/user-attachments/assets/d0a0e3c7-b353-49a0-924b-2b105bc2b47a" />


# Preview of the Final Dashboard  
To Run Dashboard:   $ python3 ./dashboard_app.py     

<img width="1430" height="995" alt="image" src="https://github.com/user-attachments/assets/22ad7711-e1b7-49fb-b0eb-9872b89763d6" />


# Lab Task (Create your own Database as below)

CREATE USER rohit WITH PASSWORD 'password';
CREATE DATABASE rohit_db OWNER rohit;
GRANT ALL PRIVILEGES ON DATABASE rohit_db TO rohit;


CREATE USER shirish WITH PASSWORD 'password';
CREATE DATABASE shirish_db OWNER shirish;
GRANT ALL PRIVILEGES ON DATABASE shirish_db TO shirish;

imatta@labs2jobs:~$ psql -h 127.0.0.1 -U shirish -d shirish_db

Password for user shirish:  password

psql (16.16 (Ubuntu 16.16-0ubuntu0.24.04.1))

SSL connection (protocol: TLSv1.3, cipher: TLS_AES_256_GCM_SHA384, compression: off)

Type "help" for help.


# create a test table
shirish_db=> create table test (id bigserial, email text);
CREATE TABLE

# inserting data into newly created table
shirish_db=> insert into test(id,email) values (1,'a@b.com');

INSERT 0 1

shirish_db=> insert into test(id,email) values (2,'sirish@example.com');

INSERT 0 1

shirish_db=> insert into test(id,email) values (3,'rohith@example.com');

INSERT 0 1


# read from the table
shirish_db=> select * from test;

 id |       email
----+--------------------

  1 | a@b.com
  
  2 | sirish@example.com
  
  3 | rohith@example.com
  
(3 rows)



shirish_db=> exit


