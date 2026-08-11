import asyncpg
import os
from dotenv import load_dotenv

load_dotenv()

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "pos_map")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASS = os.getenv("DB_PASS", "password")

DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

pool: asyncpg.Pool = None


async def get_db_pool() -> asyncpg.Pool:
    return pool


async def create_pool():
    global pool
    pool = await asyncpg.create_pool(
        dsn=DATABASE_URL,
        min_size=2,
        max_size=10,
        command_timeout=60,
    )
    print(f"✅ Database connection pool created: {DB_HOST}:{DB_PORT}/{DB_NAME}")
    return pool


async def close_pool():
    global pool
    if pool:
        await pool.close()
        print("Database connection pool closed.")
