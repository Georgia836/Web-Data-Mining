---
 How to Run

### 1. Install dependencies
```bash
py -m pip install selenium beautifulsoup4 pandas pymongo \
   streamlit scikit-learn plotly webdriver-manager \
   folium streamlit-folium
```

### 2. Run the pipeline in order
```bash
# Step 1 - Scrape data from AirBnB
py scraper.py

# Step 2 - Clean the data
py preprocess.py

# Step 3 - Upload to MongoDB (requires AUTH VPN)
py mongo_upload.py

# Step 4 - Launch the Streamlit app
py -m streamlit run app.py
```

---

##  Streamlit App Features
-  Correlation matrix — price vs property features
-  Top-10 & Bottom-10 rated listings
-  Most common amenities
-  Statistics per region
-  Interactive map with property markers
-  ML price predictor with live sliders

---

##  MongoDB
Data is stored in the Aristotle University MongoDB instance:
- **Host:** db.csd.auth.gr
- **Database:** eu
- **Collection:** team_a_listings

> Requires AUTH VPN to connect

---

##  Disclaimer
This project is for **educational purposes only**.
Scraping was conducted responsibly with time delays 
between requests to avoid overloading the server.
