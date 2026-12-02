# Arbuz dairy products

Selenium collects the Almaty milk and cream catalog. Pandas saves the raw cards, cleans them, and loads one row per product into SQLite. The first batch appears when the page opens. Arbuz adds more cards when you click "More". [Arbuz catalog](https://arbuz.kz/ru/almaty/catalog/cat/19986-moloko_slivki#/)

# How to run it

From the project folder, start Docker Desktop and run:

```sh
docker compose up --build -d
docker compose exec airflow cat /opt/airflow/standalone_admin_password.txt
```

Open [Airflow](http://localhost:8080), sign in as `admin` with that password, and open `arbuz_dairy`. If the password file is still being created, wait for Airflow to finish starting. The DAG runs daily at 5 am.
To run the scripts yourself, use the project folder and execute the following commands from terminal:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m src.scraper
python -m src.cleaner
python -m src.loader
```

Each script runs from top to bottom. Run these commands while the DAG is idle because both read and write the same files.

# Pipeline

- src/scraper.py - extracts the card's information from catalog using selenium and saves it as raw.json
- src/cleaner.py - reads those cards and cleans them. In the end validates the data and saves it as clean.json in the data folder
- src/validator.py defines the Pandera checks the cleaner runs, if the validation fails, the task is stopped.
- src/loader.py defines the table columns in pandas’ `to_sql` call and writes data/output.db. It builds the new snapshot in `data/next.db` and moves it into place after the write succeeds.
- airflow_dag.py runs the three scripts in order. compose.yaml starts Airflow, mounts the project files and exposes its web interface.

# Verified result

The December 1, 2026 manual Airflow run scraped 256 cards and stored 236 distinct products. All three tasks succeeded on their first attempt. The log also includes the earlier scheduled run.

# Inspect the result

```sh
sqlite3 data/output.db '.schema dairy_products'
sqlite3 data/output.db 'SELECT COUNT(*), COUNT(DISTINCT product_id) FROM dairy_products;'
sqlite3 data/output.db 'SELECT name, price_kzt, rating FROM dairy_products LIMIT 5;'
```