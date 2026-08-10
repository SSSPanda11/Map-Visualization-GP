import csv
import psycopg2
import os

# Connect to database
DB_HOST = os.environ.get('DB_HOST', 'localhost')
DB_NAME = os.environ.get('DB_NAME', 'pos_map')
DB_USER = os.environ.get('DB_USER', 'postgres')
DB_PASS = os.environ.get('DB_PASS', 'password')

def import_csv(filename):
    print(f"Connecting to database {DB_NAME} at {DB_HOST}...")
    try:
        conn = psycopg2.connect(host=DB_HOST, database=DB_NAME, user=DB_USER, password=DB_PASS)
        conn.autocommit = False
        cur = conn.cursor()
        
        print("Truncating existing records...")
        cur.execute("TRUNCATE TABLE pos_records;")
        
        query = """
            INSERT INTO pos_records(pos_code, latitude, longitude, circle, region, cluster, territory, me_code, geom)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, ST_SetSRID(ST_MakePoint(%s, %s), 4326))
        """
        
        count = 0
        batch_size = 10000
        batch = []
        
        print(f"Reading {filename}...")
        with open(filename, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                lat = float(row['latitude'])
                lon = float(row['longitude'])
                data = (
                    row['pos_code'], 
                    lat, 
                    lon, 
                    row['circle'], 
                    row['region'], 
                    row['cluster'], 
                    row['territory'], 
                    row['me_code'],
                    lon, lat # For ST_MakePoint(lon, lat)
                )
                batch.append(data)
                count += 1
                
                if len(batch) >= batch_size:
                    cur.executemany(query, batch)
                    conn.commit()
                    print(f"Inserted {count} records...")
                    batch = []
                    
            if batch:
                cur.executemany(query, batch)
                conn.commit()
                print(f"Inserted final batch. Total records: {count}")
                
        print("Import successfully completed.")
        
    except Exception as e:
        print(f"Error during import: {e}")
    finally:
        if 'cur' in locals(): cur.close()
        if 'conn' in locals(): conn.close()

if __name__ == "__main__":
    if not os.path.exists("dummy_pos_data.csv"):
        print("dummy_pos_data.csv not found. Please run mock_data.py first or provide your own dataset.")
    else:
        import_csv("dummy_pos_data.csv")
