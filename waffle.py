import requests
import json
import csv


url = "https://locations.wafflehouse.com/rest/locatorsearch?isSOCiLocator=true"

headers = {
    "Content-Type": "application/json",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
}

# Payload re-engineered to blow past regional constraints
payload = {
    "request": {
        "appkey": "67D5833A-80B5-4F9E-9C2B-9E7BAA634C27",
        "formdata": {
            "geoip": False,
            "dataview": "store_default",
            "limit": 3000,          # Expanded to fetch all locations at once
            "stateonly": 1,
            "searchradius": "5000", # Massive 5,000-mile radius bubble
            "geolocs": {
                "geoloc": [
                    {
                        "latitude": "39.8283",   # Centered in the middle of the US
                        "longitude": "-98.5795",
                        "country": "US"
                    }
                ]
            }
        },
        "where": {
            "or": {
                "Free Parking": {"eq": ""},
                "Free Wifi": {"eq": ""},
                "Wheelchair_Access": {"eq": ""}
            }
        }
    }
}

response = requests.post(url, json=payload, headers=headers)
data = response.json()

locations = data.get("response", {}).get("collection", [])
print(f"Retrieved {len(locations)} locations.")

# Assuming 'locations' is the list variables containing your 2,089 raw items
# locations = data["response"]["collection"]

# 1. Define strictly the columns we actually want
fieldnames = [
    "uid", 
    "name", 
    "store_number", 
    "address", 
    "city", 
    "state", 
    "zip_code", 
    "phone", 
    "latitude", 
    "longitude", 
    "website"
]

# 2. Write explicitly mapped rows to the CSV
with open("waffle_house_clean.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    
    for store in locations:
        # Pull only the flat top-level string values
        clean_row = {
            "uid": store.get("uid"),
            "name": store.get("name"),
            "store_number": store.get("clientkey"),
            "address": store.get("address1"),
            "city": store.get("city"),
            "state": store.get("state"),
            "zip_code": store.get("postalcode"),
            "phone": store.get("phone"),
            "latitude": store.get("latitude"),
            "longitude": store.get("longitude"),
            "website": store.get("website")
        }
        writer.writerow(clean_row)

print("Successfully exported a clean, flat table to waffle_house_clean.csv!")
