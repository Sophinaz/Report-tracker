import os
import psycopg2
import psycopg2.pool
import psycopg2.extras
from flask import g
import time

connection_pool = None

def init_db_pool(dsn):
    global connection_pool
    if connection_pool is None:
        try:
            connection_pool = psycopg2.pool.SimpleConnectionPool(1, 10, dsn)
            print("Database connection pool initialized successfully")
        except Exception as e:
            print(f"Failed to initialize database connection pool: {e}")
            raise

def get_db():
    global connection_pool  # ✅ explicitly declare global since we reassign

    if connection_pool is None:
        # Pool not initialized yet — initialize it
        init_db_pool(os.getenv('DATABASE_URL', 'postgresql://postgres:postgres@db:5432/report_tracker'))

    if 'db_conn' not in g:
        try:
            g.db_conn = connection_pool.getconn()
            if g.db_conn is None:
                raise Exception("Database pool returned None")
        except Exception as e:
            print(f"[DB ERROR] Failed to get connection: {e}")
            # Try rebuilding connection pool from scratch
            try:
                connection_pool = None
                init_db_pool(os.getenv('DATABASE_URL', 'postgresql://postgres:postgres@db:5432/report_tracker'))
                g.db_conn = connection_pool.getconn()
            except Exception as e2:
                print(f"[DB FATAL] Cannot recover DB pool: {e2}")
                raise e2
    return g.db_conn




def put_db():
    db_conn = g.pop('db_conn', None)
    if db_conn is not None:
        try:
            connection_pool.putconn(db_conn)
        except Exception as e:
            print(f"Error returning connection to pool: {e}")
            # If there's an error, close the connection instead of returning it
            try:
                db_conn.close()
            except:
                pass


def query(sql, params=None, one=False):
    """Execute a SELECT query and return results"""
    try:
        conn = get_db()
        cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        cur.execute(sql, params or ())
        if cur.description:
            rows = cur.fetchall()
        else:
            rows = []
        cur.close()
        return rows[0] if one and rows else rows
    except Exception as e:
        print(f"Database query error: {e}")
        print(f"SQL: {sql}")
        print(f"Params: {params}")
        raise


def execute(sql, params=None):
    """Execute an INSERT/UPDATE/DELETE query"""
    try:
        conn = get_db()
        cur = conn.cursor()
        cur.execute(sql, params or ())
        conn.commit()
        cur.close()
    except Exception as e:
        print(f"Database execute error: {e}")
        print(f"SQL: {sql}")
        print(f"Params: {params}")
        raise