import csv
import psycopg2
import os
import sys

# ── Load .env from backend/ if python-dotenv is available ──────────────────
try:
    from dotenv import load_dotenv
    # Look for .env two levels up: backend/scripts/ → backend/
    _env_path = os.path.join(os.path.dirname(__file__), "..", ".env")
    load_dotenv(dotenv_path=_env_path)
    print(f"Loaded .env from: {os.path.abspath(_env_path)}")
except ImportError:
    print("python-dotenv not installed — reading env vars from environment.")

# ── Database connection settings ───────────────────────────────────────────
DB_HOST = os.environ.get("DB_HOST", "localhost")
DB_PORT = os.environ.get("DB_PORT", "5432")
DB_NAME = os.environ.get("DB_NAME", "pos_map")
DB_USER = os.environ.get("DB_USER", "postgres")
DB_PASS = os.environ.get("DB_PASS", "password")


def find_csv(filename: str) -> str:
    """
    Resolve the CSV file path. Checks:
    1. Absolute path or relative to CWD
    2. Project root (two levels up from this script: backend/scripts/ → project root)
    3. backend/ directory
    """
    candidates = [
        filename,
        os.path.join(os.path.dirname(__file__), "..", "..", filename),  # project root
        os.path.join(os.path.dirname(__file__), "..", filename),        # backend/
    ]
    for c in candidates:
        resolved = os.path.abspath(c)
        if os.path.exists(resolved):
            print(f"Found CSV at: {resolved}")
            return resolved
    return None


def import_csv(filename: str):
    csv_path = find_csv(filename)
    if not csv_path:
        print(
            f"ERROR: '{filename}' not found.\n"
            f"Checked:\n"
            f"  1. Current working directory: {os.getcwd()}\n"
            f"  2. Project root: {os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))}\n"
            f"  3. backend/ directory"
        )
        sys.exit(1)

    print(f"Connecting to {DB_NAME} @ {DB_HOST}:{DB_PORT} as {DB_USER}...")
    try:
        conn = psycopg2.connect(
            host=DB_HOST, port=DB_PORT,
            database=DB_NAME, user=DB_USER, password=DB_PASS
        )
        conn.autocommit = False
        cur = conn.cursor()

        print("Truncating existing records...")
        cur.execute("TRUNCATE TABLE pos_records;")

        query = """
            INSERT INTO pos_records(pos_code, latitude, longitude, circle, region, cluster, territory, me_code, geom)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, ST_SetSRID(ST_MakePoint(%s, %s), 4326))
            ON CONFLICT (pos_code) DO NOTHING
        """

        count = 0
        error_count = 0
        batch_size = 10_000
        batch = []

        print(f"Reading {csv_path}...")
        with open(csv_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            # Print header so we can confirm column names
            print(f"CSV columns detected: {reader.fieldnames}")

            for row in reader:
                try:
                    lat = float(row["latitude"])
                    lon = float(row["longitude"])
                except (KeyError, ValueError) as e:
                    error_count += 1
                    if error_count <= 5:
                        print(f"  Skipping row {count + error_count}: {e} — {dict(row)}")
                    continue

                data = (
                    row["pos_code"],
                    lat,
                    lon,
                    row.get("circle", ""),
                    row.get("region", ""),
                    row.get("cluster", ""),
                    row.get("territory", ""),
                    row.get("me_code", ""),
                    lon, lat,  # For ST_MakePoint(lon, lat)
                )
                batch.append(data)
                count += 1

                if len(batch) >= batch_size:
                    cur.executemany(query, batch)
                    conn.commit()
                    print(f"  ✓ Inserted {count:,} records...")
                    batch = []

            # Final batch
            if batch:
                cur.executemany(query, batch)
                conn.commit()

        print(f"\n✅ Import complete. Total inserted: {count:,} | Skipped (errors): {error_count}")

    except psycopg2.OperationalError as e:
        print(
            f"\n❌ Database connection failed: {e}\n"
            f"Make sure Docker is running: docker-compose up -d\n"
            f"And the DB is healthy: docker ps"
        )
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        if "conn" in locals():
            conn.rollback()
        sys.exit(1)
    finally:
        if "cur" in locals():
            cur.close()
        if "conn" in locals():
            conn.close()


if __name__ == "__main__":
    csv_file = sys.argv[1] if len(sys.argv) > 1 else "dummy_pos_data.csv"
    import_csv(csv_file)
