# Chacomer gym equipment

Selenium collects the sports accessories catalog of Chacomer, a Paraguayan store. Pandas saves the raw cards, cleans them, and loads one row per product into SQLite. Prices are in Paraguayan guaraníes (PYG). [Chacomer catalog](https://www.chacomer.com.py/deportes/accesorios.html)

# How to run it

From the project folder, start Docker Desktop and run:

```sh
docker compose up --build -d
docker compose exec airflow cat /opt/airflow/standalone_admin_password.txt
```

Open [Airflow](http://localhost:8080), sign in as `admin` with that password, and open `chacomer_gym`. If the password file is still being created, wait for Airflow to finish starting. The DAG runs daily at 5 am.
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
The scraper needs Google Chrome. Inside the Docker image the container uses Chromium.

# Pipeline

- src/scraper.py - walks the catalog pages with Selenium and saves every card as raw.json. It stops when a page has no new product or has no next page.
- src/cleaner.py - reads those cards and cleans them. Cards without an online price are dropped. In the end validates the data and saves it as clean.json in the data folder.
- src/validator.py defines the Pandera checks the cleaner runs, if the validation fails, the task is stopped.
- src/loader.py defines the table columns in pandas' `to_sql` call and writes data/output.db. It builds the new snapshot in `data/next.db` and moves it into place after the write succeeds.
- airflow_dag.py runs the three scripts in order. compose.yaml starts Airflow, mounts the project files and exposes its web interface. Dockerfile adds Chromium and the Python packages.

# Columns

| column | meaning |
| --- | --- |
| product_id | Chacomer product number |
| name | product name from the catalog card |
| brand | brand shown on the card, for example BRAVO or ATHLETIC |
| category | catalog page title, ACCESORIOS |
| price_pyg | online price in guaraníes |
| old_price_pyg | regular price before the discount, empty when there is no discount |
| discount_percent | discount shown on the card, empty when there is no discount |
| url | product page |

# Inspect the result

```sh
sqlite3 data/output.db '.schema gym_products'
sqlite3 data/output.db 'SELECT COUNT(*), COUNT(DISTINCT product_id) FROM gym_products;'
sqlite3 data/output.db 'SELECT name, brand, price_pyg, discount_percent FROM gym_products LIMIT 5;'
```
