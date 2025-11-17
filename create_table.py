import os
import psycopg2


def get_db_connection():
    conn = psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        database=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD)
    cur = conn.cursor()
    return conn, cur



def close_db_connection(conn, cur):
    cur.close()
    conn.close()


DB_HOST = os.getenv("DB_HOST", "localhost")
DB_NAME = os.getenv("DB_NAME", "postgres")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "EM:IwltdoM,jnoi")
DB_PORT = os.getenv("DB_PORT", 5432)


def create_table():
    conn_init, cur_init = get_db_connection()
    cur_init.execute(f"""
            CREATE TABLE IF NOT EXISTS mails_and_uuid(
                mails VARCHAR(100), 
                uuid VARCHAR(100)
            );
        """)
    conn_init.commit()
    close_db_connection(conn_init, cur_init)


if __name__ == "__main__":
    create_table()
