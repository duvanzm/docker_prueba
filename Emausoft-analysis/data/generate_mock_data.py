"""Genera mocks locales para ventas, clientes y regiones."""

import csv
import json
import os
import random
from datetime import datetime, timedelta
from typing import Any

import requests

random.seed(42)

BASE_DIR = os.path.dirname(__file__)
PROJECT_DIR = os.path.dirname(BASE_DIR)

DEFAULT_RANDOMUSER_URL = "https://randomuser.me/api/?results=100"
DEFAULT_RESTCOUNTRIES_URL = "https://restcountries.com/v3.1/all?fields=name,flags"

PRODUCT_LINES = {
    "S10_": "Classic Cars",
    "S12_": "Motorcycles",
    "S18_": "Planes",
    "S24_": "Ships",
    "S32_": "Trains",
    "S50_": "Trucks and Buses",
    "S700_": "Vintage Cars",
}

PRODUCT_CODES = [
    "S10_1678", "S10_1949", "S10_2016", "S10_4757", "S10_4962",
    "S12_1099", "S12_1108", "S12_2823", "S12_3148", "S12_3380",
    "S18_1097", "S18_1129", "S18_1342", "S18_1367", "S18_1589",
    "S18_1749", "S18_1889", "S18_1984", "S18_2238", "S18_2319",
    "S24_1046", "S24_1444", "S24_1578", "S24_2360", "S24_3151",
    "S32_1268", "S32_2206", "S32_3207", "S50_1341", "S50_1392",
    "S700_1138", "S700_2047", "S700_3167", "S700_4002",
]

COUNTRY_CONTEXT = {
    "United States": ["New York", "Las Vegas", "San Francisco", "Bridgewater", "Seattle", "Denver"],
    "France": ["Paris", "Lyon", "Marseille", "Nice"],
    "Spain": ["Madrid", "Barcelona", "Valencia", "Seville"],
    "Australia": ["Sydney", "Melbourne", "Brisbane", "Perth"],
    "United Kingdom": ["London", "Manchester", "Birmingham", "Leeds"],
    "Italy": ["Milan", "Rome", "Florence", "Turin"],
    "Finland": ["Espoo", "Helsinki", "Tampere"],
    "Norway": ["Bergen", "Oslo", "Trondheim"],
    "Denmark": ["Copenhagen", "Aarhus", "Odense"],
    "Germany": ["Frankfurt", "Berlin", "Munich", "Hamburg"],
    "Sweden": ["Stockholm", "Gothenburg", "Malmo"],
    "Belgium": ["Brussels", "Antwerp", "Ghent"],
    "Switzerland": ["Geneva", "Zurich", "Basel"],
    "Japan": ["Tokyo", "Osaka", "Kyoto"],
    "Singapore": ["Singapore"],
}

COUNTRY_WEIGHTS = {
    "United States": 30,
    "France": 12,
    "Spain": 10,
    "Australia": 8,
    "United Kingdom": 10,
    "Italy": 6,
    "Finland": 3,
    "Norway": 3,
    "Denmark": 3,
    "Germany": 5,
    "Sweden": 4,
    "Belgium": 3,
    "Switzerland": 2,
    "Japan": 4,
    "Singapore": 2,
}

COUNTRY_GEO_FALLBACK = {
    "United States": {
        "cca2": "US",
        "region": "Americas",
        "subregion": "Northern America",
        "continents": ["North America"],
        "latlng": [38.0, -97.0],
    },
    "France": {
        "cca2": "FR",
        "region": "Europe",
        "subregion": "Western Europe",
        "continents": ["Europe"],
        "latlng": [46.0, 2.0],
    },
    "Spain": {
        "cca2": "ES",
        "region": "Europe",
        "subregion": "Southern Europe",
        "continents": ["Europe"],
        "latlng": [40.0, -4.0],
    },
    "Australia": {
        "cca2": "AU",
        "region": "Oceania",
        "subregion": "Australia and New Zealand",
        "continents": ["Oceania"],
        "latlng": [-27.0, 133.0],
    },
    "United Kingdom": {
        "cca2": "GB",
        "region": "Europe",
        "subregion": "Northern Europe",
        "continents": ["Europe"],
        "latlng": [54.0, -2.0],
    },
    "Italy": {
        "cca2": "IT",
        "region": "Europe",
        "subregion": "Southern Europe",
        "continents": ["Europe"],
        "latlng": [42.0, 12.0],
    },
    "Finland": {
        "cca2": "FI",
        "region": "Europe",
        "subregion": "Northern Europe",
        "continents": ["Europe"],
        "latlng": [64.0, 26.0],
    },
    "Norway": {
        "cca2": "NO",
        "region": "Europe",
        "subregion": "Northern Europe",
        "continents": ["Europe"],
        "latlng": [62.0, 10.0],
    },
    "Denmark": {
        "cca2": "DK",
        "region": "Europe",
        "subregion": "Northern Europe",
        "continents": ["Europe"],
        "latlng": [56.0, 10.0],
    },
    "Germany": {
        "cca2": "DE",
        "region": "Europe",
        "subregion": "Western Europe",
        "continents": ["Europe"],
        "latlng": [51.0, 9.0],
    },
    "Sweden": {
        "cca2": "SE",
        "region": "Europe",
        "subregion": "Northern Europe",
        "continents": ["Europe"],
        "latlng": [62.0, 15.0],
    },
    "Belgium": {
        "cca2": "BE",
        "region": "Europe",
        "subregion": "Western Europe",
        "continents": ["Europe"],
        "latlng": [50.8333, 4.0],
    },
    "Switzerland": {
        "cca2": "CH",
        "region": "Europe",
        "subregion": "Western Europe",
        "continents": ["Europe"],
        "latlng": [47.0, 8.0],
    },
    "Japan": {
        "cca2": "JP",
        "region": "Asia",
        "subregion": "Eastern Asia",
        "continents": ["Asia"],
        "latlng": [36.0, 138.0],
    },
    "Singapore": {
        "cca2": "SG",
        "region": "Asia",
        "subregion": "South-Eastern Asia",
        "continents": ["Asia"],
        "latlng": [1.3667, 103.8],
    },
}


def _load_env(path: str) -> None:
    if not os.path.exists(path):
        return

    with open(path, encoding="utf-8") as f:
        for raw_line in f:
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def _get_env_url(name: str, default: str) -> str:
    _load_env(os.path.join(PROJECT_DIR, ".env"))
    return os.getenv(name, default).strip()


def _safe_get_json(url: str, fallback_factory, timeout: int = 10) -> Any:
    try:
        response = requests.get(url, timeout=timeout)
        response.raise_for_status()
        return response.json()
    except Exception:
        return fallback_factory()


def _random_country() -> str:
    return random.choice(list(COUNTRY_CONTEXT.keys()))


def _country_to_city(country: str) -> str:
    return random.choice(COUNTRY_CONTEXT.get(country, ["Unknown City"]))


def _get_product_line(code: str) -> str:
    for prefix, line in PRODUCT_LINES.items():
        if code.startswith(prefix):
            return line
    return "Other"


def _random_date(start: datetime, end: datetime) -> datetime:
    delta = end - start
    return start + timedelta(days=random.randint(0, delta.days))


def _fallback_randomuser() -> dict[str, list[dict[str, Any]]]:
    first_names = [
        "Emma", "Liam", "Noah", "Olivia", "William", "Ava", "James", "Isabella", "Oliver", "Sophia",
        "Benjamin", "Mia", "Elijah", "Charlotte", "Lucas", "Amelia", "Mason", "Harper", "Logan", "Evelyn",
        "Alexander", "Abigail", "Ethan", "Emily", "Daniel", "Elizabeth", "Aiden", "Mila", "Henry", "Ella",
        "Jackson", "Avery", "Sebastian", "Sofia", "Carter", "Camila", "Matthew", "Aria", "Jayden", "Scarlett",
        "Dylan", "Victoria", "Michael", "Madison", "Owen", "Luna", "Gabriel", "Grace", "Samuel", "Chloe",
        "Christopher", "Penelope", "Anthony", "Layla", "Isaiah", "Riley", "Andrew", "Zoey", "Lincoln", "Nora",
        "Nolan", "Lily", "Nathan", "Eleanor", "Caleb", "Hannah", "Ryan", "Lillian", "Adrian", "Addison",
        "Cameron", "Aubrey", "Hudson", "Ellie", "Eli", "Stella", "Landon", "Natalie", "Charles", "Zoe",
        "Brayden", "Leah", "Jonathan", "Hazel", "Hunter", "Violet", "Wyatt", "Aurora", "Colton", "Savannah",
        "Julian", "Audrey", "Aaron", "Brooklyn", "Dominic", "Bella", "Nicholas", "Claire", "Juan", "Skylar",
    ]
    last_names = [
        "Garcia", "Martinez", "Rodriguez", "Lopez", "Gonzalez", "Wilson", "Anderson", "Thomas", "Taylor", "Moore",
        "Jackson", "Martin", "Lee", "Perez", "Thompson", "White", "Harris", "Sanchez", "Clark", "Ramirez",
        "Lewis", "Robinson", "Walker", "Young", "Allen", "King", "Wright", "Scott", "Torres", "Nguyen",
        "Hill", "Flores", "Green", "Adams", "Nelson", "Baker", "Hall", "Rivera", "Campbell", "Mitchell",
        "Carter", "Roberts", "Gomez", "Phillips", "Evans", "Turner", "Diaz", "Parker", "Cruz", "Edwards",
        "Collins", "Reyes", "Stewart", "Morris", "Morales", "Murphy", "Cook", "Rogers", "Gutierrez", "Ortiz",
        "Morgan", "Cooper", "Peterson", "Bailey", "Reed", "Kelly", "Howard", "Ramos", "Kim", "Cox",
        "Ward", "Richardson", "Watson", "Brooks", "Chavez", "Wood", "James", "Bennett", "Gray", "Mendoza",
        "Ruiz", "Hughes", "Price", "Alvarez", "Castillo", "Sanders", "Patel", "Myers", "Long", "Ross",
        "Foster", "Jimenez", "Powell", "Jenkins", "Perry", "Russell", "Sullivan", "Bell", "Coleman", "Butler",
    ]

    results = []
    for i in range(100):
        country = _random_country()
        results.append({
            "name": {
                "first": first_names[i],
                "last": last_names[i],
            },
            "location": {
                "city": _country_to_city(country),
                "country": country,
            },
            "nat": COUNTRY_GEO_FALLBACK[country]["cca2"],
        })

    return {"results": results}


def _fallback_restcountries() -> list[dict[str, Any]]:
    countries = []
    for country, meta in COUNTRY_GEO_FALLBACK.items():
        countries.append({
            "name": {"common": country},
            "cca2": meta["cca2"],
            "region": meta["region"],
            "subregion": meta["subregion"],
            "continents": meta["continents"],
            "latlng": meta["latlng"],
        })
    return countries


def generate_sales_csv(regions_data: list[dict[str, Any]]) -> None:
    region_names = [row.get("name", {}).get("common", "") for row in regions_data if row.get("name")]
    available_countries = [country for country in COUNTRY_CONTEXT if country in region_names]
    country_pool = available_countries or list(COUNTRY_CONTEXT.keys())
    country_weights = [COUNTRY_WEIGHTS[country] for country in country_pool]

    rows = []
    order_num = 10100
    start_date = datetime(2003, 1, 6)
    end_date = datetime(2005, 5, 31)

    for _ in range(2823):
        order_date = _random_date(start_date, end_date)
        product_code = random.choice(PRODUCT_CODES)
        country = random.choices(country_pool, weights=country_weights, k=1)[0]
        qty = random.randint(20, 97)
        price = round(random.uniform(26.88, 100.0), 2)
        sales = round(qty * price * random.uniform(0.9, 1.1), 2)

        rows.append({
            "ORDERNUMBER": order_num,
            "QUANTITYORDERED": qty,
            "PRICEEACH": price,
            "ORDERLINENUMBER": random.randint(1, 18),
            "SALES": sales,
            "ORDERDATE": order_date.strftime("%m/%d/%Y %H:%M"),
            "STATUS": random.choices(["Shipped", "Resolved", "Cancelled", "On Hold", "In Process"], weights=[80, 7, 5, 3, 5])[0],
            "QTR_ID": (order_date.month - 1) // 3 + 1,
            "MONTH_ID": order_date.month,
            "YEAR_ID": order_date.year,
            "PRODUCTLINE": _get_product_line(product_code),
            "MSRP": random.randint(33, 214),
            "PRODUCTCODE": product_code,
            "CUSTOMERNAME": f"Customer_{random.randint(100, 999)}",
            "PHONE": f"555-{random.randint(1000, 9999)}",
            "ADDRESSLINE1": f"{random.randint(1, 999)} Main St",
            "CITY": _country_to_city(country),
            "POSTALCODE": str(random.randint(10000, 99999)),
            "COUNTRY": country,
            "CONTACTLASTNAME": "Smith",
            "CONTACTFIRSTNAME": "John",
            "DEALSIZE": random.choices(["Small", "Medium", "Large"], weights=[40, 45, 15])[0],
        })
        if random.random() > 0.7:
            order_num += 1

    sales_path = os.path.join(BASE_DIR, "sales_data_sample.csv")
    with open(sales_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    print(f"sales_data_sample.csv generado con {len(rows)} filas")


def generate_randomuser_json() -> None:
    api_url = _get_env_url("API_URL_CLIENTES", DEFAULT_RANDOMUSER_URL)
    raw_data = _safe_get_json(api_url, _fallback_randomuser)

    results = []
    for index, user in enumerate(raw_data.get("results", []), start=1):
        location = user.get("location", {})
        results.append({
            "cliente_id": index,
            "name": {
                "first": user.get("name", {}).get("first", f"Name{index}"),
                "last": user.get("name", {}).get("last", f"Last{index}"),
            },
            "location": {
                "city": location.get("city", _country_to_city(_random_country())),
                "country": location.get("country", _random_country()),
            },
            "nat": user.get("nat", COUNTRY_GEO_FALLBACK.get(location.get("country", ""), {}).get("cca2", "")),
        })

    randomuser_path = os.path.join(BASE_DIR, "randomuser_response.json")
    with open(randomuser_path, "w", encoding="utf-8") as f:
        json.dump({"results": results}, f, indent=2, ensure_ascii=False)

    print("randomuser_response.json generado con 100 usuarios")


def generate_restcountries_json() -> list[dict[str, Any]]:
    api_url = _get_env_url("API_URL_REGIONES", DEFAULT_RESTCOUNTRIES_URL)
    raw_data = _safe_get_json(api_url, _fallback_restcountries)

    enriched = []
    for row in raw_data:
        country_name = row.get("name", {}).get("common") if isinstance(row.get("name"), dict) else row.get("name")
        if not country_name:
            continue
        fallback = COUNTRY_GEO_FALLBACK.get(country_name, {})
        enriched.append({
            "name": {"common": country_name},
            "cca2": row.get("cca2", fallback.get("cca2", "")),
            "region": row.get("region", fallback.get("region", "")),
            "subregion": row.get("subregion", fallback.get("subregion", "")),
            "continents": row.get("continents", fallback.get("continents", [""])),
            "latlng": row.get("latlng", fallback.get("latlng", [])),
            "flags": row.get("flags", {}),
        })

    restcountries_path = os.path.join(BASE_DIR, "restcountries_response.json")
    with open(restcountries_path, "w", encoding="utf-8") as f:
        json.dump(enriched, f, indent=2, ensure_ascii=False)

    print(f"restcountries_response.json generado con {len(enriched)} países")
    return enriched


def main() -> None:
    regions_data = generate_restcountries_json()
    generate_sales_csv(regions_data)
    generate_randomuser_json()


if __name__ == "__main__":
    main()
