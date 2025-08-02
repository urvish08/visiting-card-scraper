import streamlit as st
import requests
from bs4 import BeautifulSoup
import gspread
from oauth2client.service_account import ServiceAccountCredentials
from PIL import Image
import time

# Load logo
logo = Image.open("C:\\Coding\\visiting-card-scraper\\scraper.png")  # Optional, use your branding here
st.set_page_config(page_title="Visiting Card Scraper", page_icon="📇")

st.image(logo, width=200)
st.title("🧠 Visiting Card Scraper Tool")
st.write("Scrape and tag business data from IndiaMart and save to Google Sheets with one click.")

# Google Sheets Setup
scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
creds = ServiceAccountCredentials.from_json_keyfile_name("creds.json", scope)
client = gspread.authorize(creds)
sheet = client.open("Visiting Card Data").sheet1

# User Inputs
category = st.text_input("Enter Business Category (e.g., Cybersecurity)", "Cybersecurity")
city = st.text_input("Enter City (e.g., Mumbai)", "Mumbai")
start_btn = st.button("Scrape & Save")

# Header Setup
headers = sheet.row_values(1)
if not headers or headers != ["Name", "Company", "Phone", "Email", "Category", "Location", "Tags"]:
    sheet.insert_row(["Name", "Company", "Phone", "Email", "Category", "Location", "Tags"], 1)

if start_btn:
    st.info("Scraping started... please wait.")
    url = f"https://dir.indiamart.com/search.mp?ss={category}&cq={city}"
    headers = {'User-Agent': 'Mozilla/5.0'}

    try:
        res = requests.get(url, headers=headers)
        soup = BeautifulSoup(res.text, 'html.parser')

        cards = soup.find_all("div", class_="r-cl")
        count = 0

        for card in cards:
            try:
                name = card.find("a", class_="cmpname").text.strip()
                company = name
                phone = ""
                email = ""
                tag = f"{category}, {city}"

                sheet.append_row([name, company, phone, email, category, city, tag])
                count += 1
                time.sleep(1)
            except Exception as e:
                continue

        st.success(f"✅ Done! {count} entries added to Google Sheet.")
        st.link_button("📄 View Google Sheet", "https://docs.google.com/spreadsheets/d/17Wy_E2mYFfsXBI2RL4V6shS0pUsP7lrUgVTdr2p3fng/edit?usp=sharing")  # Add your real link

    except Exception as e:
        st.error(f"Something went wrong: {e}")
