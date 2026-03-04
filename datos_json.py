import os
import json
from pymongo import MongoClient
from bson import json_util

from dotenv import load_dotenv

load_dotenv()

MONGODB_URI = os.environ.get("MONGODB_URI")
DB_NAME = os.environ.get("MONGODB_DB")

RECIPES_JSON = "recipes.json"
COL_RECIPES = "recipes"

def require_env(name: str) -> str:
    v = os.environ.get(name)
    if not v:
        raise RuntimeError(f"Falta la variable de entorno {name}.")
    return v

def main():
    uri = require_env("MONGODB_URI")
    client = MongoClient(uri)
    db = client[DB_NAME]

    with open(RECIPES_JSON, "r", encoding="utf-8") as f:
        recipes = json_util.loads(f.read())

    db[COL_RECIPES].insert_many(recipes)
    print(f"{len(recipes)} recetas insertadas en '{COL_RECIPES}'.")

main()