import csv
import random

def generate_mock_pos(filename, num_records=350000):
    print(f"Generating {num_records} mock POS records... this may take a moment.")
    
    circles = ['Dhaka', 'Chittagong', 'Sylhet', 'Rajshahi', 'Khulna']
    regions_map = {
        'Dhaka': ['Dhaka North', 'Dhaka South', 'Gazipur', 'Narayanganj'],
        'Chittagong': ['Ctg Central', 'Comilla', 'Noakhali'],
        'Sylhet': ['Sylhet City', 'Habiganj', 'Sunamganj'],
        'Rajshahi': ['Rajshahi City', 'Bogra', 'Pabna'],
        'Khulna': ['Khulna City', 'Jessore', 'Kushtia']
    }

    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['pos_code', 'latitude', 'longitude', 'circle', 'region', 'cluster', 'territory', 'me_code'])
        
        for i in range(1, num_records + 1):
            pos_code = f"POS{i:07d}"
            lat = round(random.uniform(20.5, 26.5), 6)  # Approx Bangladesh bounds
            lon = round(random.uniform(88.0, 92.5), 6)
            circle = random.choice(circles)
            region = random.choice(regions_map[circle])
            cluster = f"{region}-Cluster-{random.randint(1, 10)}"
            territory = f"{cluster}-Territory-{random.randint(1, 5)}"
            me_code = f"ME-{random.randint(100, 999)}"
            
            writer.writerow([pos_code, lat, lon, circle, region, cluster, territory, me_code])
            
            if i % 50000 == 0:
                print(f"{i} records generated...")
                
    print(f"Completed writing to {filename}")

if __name__ == "__main__":
    generate_mock_pos("dummy_pos_data.csv")
