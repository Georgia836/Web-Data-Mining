import pandas as pd
import re

df = pd.read_csv("airbnb_data.csv")

# PRICE CLEAN UP
def clean_price(text):
    try:
        return float(re.sub(r'[^\d.]', '', str(text).replace(',', '.')))
    except:
        return None

df["price_per_night"] = df["price_per_night"].apply(clean_price)

# CLEAN UP IN  GUESTS, BEDS, BEDROOMS
def extract_number(text):
    try:
        numbers = re.findall(r'\b\d{1,2}\b', str(text))
        return int(numbers[0]) if numbers else None
    except:
        return None

df["guests"] = df["guests"].apply(extract_number)
df["beds"] = df["beds"].apply(extract_number)
df["bedrooms"] = df["bedrooms"].apply(extract_number)

# BATH CLEAN UP 
def clean_baths(text):
    try:
        text = str(text).replace(',', '.')
        numbers = re.findall(r'\d+\.?\d*', text)
        return float(numbers[0]) if numbers else None
    except:
        return None

df["baths"] = df["baths"].apply(clean_baths)

#  NUM_REVIEWS CLEAN UP 
def clean_reviews(text):
    try:
        text = str(text).replace('.', '').replace(',', '')
        numbers = re.findall(r'\d+', text)
        return int(numbers[0]) if numbers else None
    except:
        return None

df["num_reviews"] = df["num_reviews"].apply(clean_reviews)

#  HOST NAME CLEAN UP 
def clean_host(text):
    try:
        text = str(text)
        text = re.split(r'Superhost|χρόνια|μήνες', text)[0]
        return text.strip()
    except:
        return None

df["host_name"] = df["host_name"].apply(clean_host)


df.to_csv("airbnb_clean.csv", index=False, encoding="utf-8")
print("Stored in airbnb_clean.csv")
print(df[["price_per_night", "guests", "beds", "bedrooms", "baths", "host_name"]].head(5))
