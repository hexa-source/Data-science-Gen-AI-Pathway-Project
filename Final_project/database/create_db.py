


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
    database="test_db",
    user = "john",
    password = "john1",
    port = 5432
)

"""Let create table"""
cur = conn.cursor()
cur.execute(
    """CREATE TABLE feedback_db(
    comment_id SERIAL PRIMARY KEY,
    course_code VARCHAR (50) UNIQUE NOT NULL,
    season VARCHAR (100) UNIQUE NOT NULL,
    rating INTEGER UNIQUE NOT NULL),
    raw_text VARCHAR (1000) UNIQUE NOT NULL,
    true_theme VARCHAR (100) UNIQUE NOT NULL;"""
)

conn.commit()

cur.close()
conn.close()

