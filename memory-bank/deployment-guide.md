# Deployment Guide

## Prerequisites
- Server with Ubuntu Linux / Debian (Minimum 2 Core CPU, 4GB RAM recommended).
- Docker and Docker Compose installed.
- Domain Name & SSL certificate (Nginx/Traefik).

## Method: Docker Compose
The system is built entirely on containerization.

1. **Clone the repository** to the host machine.
2. **Setup environment parameters**: Duplicate `.env.example` to `.env`. Configure your `POSTGRES_PASSWORD` and `POSTGRES_USER`.
3. **Spin up Network**: Run `docker-compose up -d --build`. This will:
   - Start the PostGIS database.
   - Run the API layer, linking it to the DB container.
   - Run the Next.js Frontend.
4. **Data Seed**: If this is a fresh setup, execute the script to import Excel/CSV files `docker-compose exec api python scripts/ingest.py ./data/latest.csv`.

## Backup Strategy
- Dump db occasionally: `docker exec -t [db_container_name] pg_dumpall -c -U [username] > dump_`date +%d-%m-%Y"_"%H_%M_%S`.sql`