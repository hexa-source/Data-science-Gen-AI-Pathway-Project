


import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
from psycopg2 import sql

"""connect to default postgres database"""

conn = psycopg2.connect(
    database = "postgres",
    user = "john",
    password = "john1",
    host = "localhost",
    port = 5432
)
conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
cur = conn.cursor()

cur.execute("SELECT 1 FROM pg_database WHERE datname= %s", ("student_feedback_db",))
if not cur.fetchone():
    cur.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier("student_feedback_db")))

cur.close()
conn.close()



"""Connect python with database"""
conn = psycopg2.connect(
    database="student_feedback_db",
    user = "john",
    password = "john1",
    port = 5432
)

"""Let create table"""
cur = conn.cursor()
cur.execute(
    """CREATE TABLE student_feedback(
    comment_id SERIAL PRIMARY KEY,
    course_code VARCHAR (50) NOT NULL,
    season VARCHAR (100) NOT NULL,
    rating INTEGER NOT NULL,
    clean_feedback VARCHAR (1000) NOT NULL,
    label VARCHAR (100) NOT NULL);"""
)

conn.commit()

cur.close()
conn.close()

