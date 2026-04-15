import time
import pandas as pd
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup

REGIONS = [
    "Ampelokipoi-Menemeni, Thessaloniki, Greece",
    "Evosmos, Thessaloniki, Greece",
    "Stavroupoli, Thessaloniki, Greece"
]

def create_driver():
     
    options = webdriver.ChromeOptions()
    options.add_argument("--start-maximized")
    
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option("useAutomationExtension", False)
    
    driver = webdriver.Chrome(
        service=Service(ChromeDriverManager().install()),
        options=options
    )
    
    return driver

def get_listing_urls(driver, region):
    url = f"https://www.airbnb.com/s/{region.replace(' ', '%20')}/homes"
    
    print(f"I am searching in the region : {region}")
    
    driver.get(url)
    time.sleep(5)
    soup = BeautifulSoup(driver.page_source, "html.parser")
    
    links = []
    for a in soup.find_all("a", href=True):
        href = a["href"]
       
        if "/rooms/" in href:
            full_url = "https://www.airbnb.com" + href
            if full_url not in links:
                links.append(full_url)
    
    print(f"I found  {len(links)} places in  {region}")
    
    return links

def scrape_listing(driver, url, region):
    driver.get(url)
    time.sleep(5)
    
    soup = BeautifulSoup(driver.page_source, "html.parser")
    
    data = {
        "url": url,
        "region": region,
        "price_per_night": None,
        "guests": None,
        "beds": None,
        "bedrooms": None,
        "baths": None,
        "superhost": False,
        "guest_favourite": False,
        "review_index": None,
        "num_reviews": None,
        "host_name": None,
        "characteristics": [],
        "latitude": None,
        "longitude": None
    }
    
    # PRICE
    try:
        
        for span in soup.find_all("span"):
            text = span.get_text(strip=True)
            if "€" in text and "night" in text.lower():
                data["price_per_night"] = text
                break
            elif "€" in text and len(text) < 20:
                data["price_per_night"] = text
                break
    except:
        pass
    
   # GUESTS, BEDS, BEDROOMS, BATHS 
    try:
        for li in soup.find_all("li"):
            text = li.get_text(strip=True).lower()
            if "επισκέπτ" in text or "guest" in text:
                data["guests"] = text
            elif "κρεβάτι" in text and "υπνοδωμάτιο" not in text or "bed" in text and "bedroom" not in text:
                data["beds"] = text
            elif "υπνοδωμάτιο" in text or "bedroom" in text:
                data["bedrooms"] = text
            elif "μπάν" in text or "bath" in text:
                data["baths"] = text
    except:
        pass

    # HOST NAME
    try:
        for li in soup.find_all("li"):
            text = li.get_text(strip=True)
            if text in ["Elena", "Maria", "George"] or (len(text) < 30 and text.istitle()):
                pass

        for span in soup.find_all(["span", "div", "h2"]):
            text = span.get_text(strip=True)
            if text.startswith("Hosted by") or text.startswith("Οικοδεσπότης:"):
                data["host_name"] = text.replace("Hosted by", "").replace("Οικοδεσπότης:", "").strip()
                break
    except:
        pass
    
    # SUPERHOST
    try:
        page_text = soup.get_text().lower()
        if "superhost" in page_text:
            data["superhost"] = True
    except:
        pass
    
    # GUEST FAVOURITE
    try:
        if "guest favourite" in page_text or "guest favorite" in page_text:
            data["guest_favourite"] = True
    except:
        pass
    
    # REVIEW INDEX & ΑΡΙΘΜΟΣ REVIEWS 
    try:
        for span in soup.find_all("span"):
            text = span.get_text(strip=True)
            
            if "κριτικ" in text.lower() and any(c.isdigit() for c in text):
                if len(text) < 20:
                    data["num_reviews"] = text
            
            if len(text) < 6:
                try:
                    val = float(text.replace(',', '.'))
                    if 1.0 <= val <= 5.0:
                        data["review_index"] = val
                except:
                    pass
    except:
        pass
    
    #  HOST NAME
    try:
        for div in soup.find_all(["div", "span", "h2"]):
            text = div.get_text(strip=True)
            if text.startswith("Hosted by") or text.startswith("Host:"):
                data["host_name"] = text.replace("Hosted by", "").strip()
                break
    except:
        pass
    
    #  CHARACTERISTICS
    try:
        characteristics = []
        for div in soup.find_all("div"):
            text = div.get_text(strip=True)
            if any(word in text.lower() for word in ["wifi", "kitchen", "parking", 
                "pool", "washer", "dryer", "air conditioning", "heating", "tv"]):
                if len(text) < 30:
                    characteristics.append(text)
        data["characteristics"] = list(set(characteristics))
    except:
        pass
    
    # LATITUDE / LONGITUDE 
    try:
        page_source = driver.page_source
        import re
        lat_match = re.search(r'"lat":([-\d.]+)', page_source)
        lng_match = re.search(r'"lng":([-\d.]+)', page_source)
        if lat_match and lng_match:
            data["latitude"] = float(lat_match.group(1))
            data["longitude"] = float(lng_match.group(1))
    except:
        pass
    
    return data

def main():
   
    driver = create_driver()
    all_data = []
    
    for region in REGIONS:
        urls = get_listing_urls(driver, region)
        
        for i, url in enumerate(urls):
            print(f"Scraping {i+1}/{len(urls)}: {url}")
            
            data = scrape_listing(driver, url, region)
            all_data.append(data)
            
            time.sleep(2)
    
    driver.quit()
    
    df = pd.DataFrame(all_data)
    df.to_csv("airbnb_data.csv", index=False, encoding="utf-8")
    print(f" Stored {len(all_data)} places in  airbnb_data.csv")

if __name__ == "__main__":
    main()