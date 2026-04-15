import pandas as pd
from pymongo import MongoClient


client = MongoClient(
    host="db.csd.auth.gr",
    port=27117,
    username="eu",
    password="Gm8WQhwE",
    authSource="admin"
)

db = client["eu"]
collection = db["team_a_listings"]


df = pd.read_csv("airbnb_clean.csv")


records = df.to_dict(orient="records")


collection.insert_many(records)

print(f"Uploaded {len(records)} places/houses in MongoDB")


count = collection.count_documents({})
print(f"Total number of documents in MongoDB: {count}")

client.close()
print("The connection is closed")
