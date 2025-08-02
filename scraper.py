import streamlit as st
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
import gspread
from oauth2client.service_account import ServiceAccountCredentials
import time

st.set_page_config(page_title="Visiting Card Scraper", page_icon="📇")
st.title("📇 YellowPages Visiting Card Scraper Tool")
st.write("Scrapes business listings (Name, Phone, City) from YellowPages.in and saves to Google Sheet.")

# Google Sheets Setup
scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
creds = ServiceAccountCredentials.from_json_keyfile_name("creds.json", scope)
client = gspread.authorize(creds)
sheet = client.open_by_url("https://docs.google.com/spreadsheets/d/17Wy_E2mYFfsXBI2RL4V6shS0pUsP7lrUgVTdr2p3fng/edit?usp=sharing").sheet1

# Header check
headers = sheet.row_values(1)
if not headers or headers != ["Name", "Phone", "City", "Category", "Tags"]:
    sheet.insert_row(["Name", "Phone", "City", "Category", "Tags"], 1)

# User input
category = st.text_input("Enter Business Category", "Cybersecurity")
city = st.text_input("Enter City", "Mumbai")
go = st.button("Scrape & Save to Google Sheet")

if go:
    st.info("Launching browser and scraping...")
    options = Options()
    options.add_argument("--headless")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1920,1080")
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

    try:
        url = f"https://www.yellowpages.in/search?query={category}+{city}"
        driver.get(url)
        time.sleep(5)

        listings = driver.find_elements(By.CLASS_NAME, "ypgListing")
        count = 0

        for listing in listings:
            try:
                name = listing.find_element(By.CLASS_NAME, "ypgListingTitle").text.strip()
                phone = listing.find_element(By.CLASS_NAME, "callYpg").text.strip()
                location = listing.find_element(By.CLASS_NAME, "listingLocation").text.strip()
                tags = f"{category}, {city}"
                sheet.append_row([name, phone, location, category, tags])
                count += 1
                time.sleep(1)
            except:
                continue

        driver.quit()
        st.success(f"✅ Done! {count} entries added.")
        st.link_button("📄 View Google Sheet", "https://docs.google.com/spreadsheets/d/17Wy_E2mYFfsXBI2RL4V6shS0pUsP7lrUgVTdr2p3fng/edit?usp=sharing")
    except Exception as e:
        driver.quit()
        st.error(f"Error: {e}")
