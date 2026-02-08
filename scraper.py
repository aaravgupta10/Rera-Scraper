from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import pandas as pd
import time
import csv

#for security reasons, I have used sample username and password.
USERNAME = "12345"
PASSWORD = "12345" 

options = Options()
options.add_argument("--headless=new") 
options.add_argument("--window-size=1920,1080")
options.add_argument("--disable-gpu")

driver = webdriver.Chrome(options=options)
wait = WebDriverWait(driver, 20)

# ---- LOGIN ----
driver.get("https://rera.karnataka.gov.in/publicDomainLoginPage")
wait.until(EC.visibility_of_element_located((By.ID, "loginIdfld"))).send_keys(USERNAME)
wait.until(EC.visibility_of_element_located((By.ID, "passwordfld"))).send_keys(PASSWORD)
wait.until(EC.element_to_be_clickable((By.NAME, "btn1"))).click()
time.sleep(5)

# ---- APPROVED AGENTS ----
wait.until(EC.element_to_be_clickable((By.LINK_TEXT, "Approved Agents"))).click()
time.sleep(5)

# ---- SETUP CSV FILE ----
filename = "rera_agents_realtime.csv"

# We use generic headers because we know the site gives 13 columns (some hidden)
# We can rename these in Excel later easily.
headers = [f"Column_{i+1}" for i in range(13)]

# Create the file and write headers immediately
with open(filename, 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(headers)

page_number = 1

while True:
    print(f"Scraping page {page_number}...")

    try:
        table = wait.until(EC.presence_of_element_located((By.TAG_NAME, "table")))
        
        # Get all rows (skipping the header row)
        rows = table.find_elements(By.TAG_NAME, "tr")[1:]
        
        data_to_save = []
        for row in rows:
            cols = row.find_elements(By.TAG_NAME, "td")
            row_text = [col.text.strip() for col in cols]
            data_to_save.append(row_text)

        # ---- APPEND TO CSV IMMEDIATELY ----
        with open(filename, 'a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerows(data_to_save)

        # Check for Next button
        next_button = driver.find_element(By.LINK_TEXT, "Next")
        if "disabled" in next_button.get_attribute("class").lower():
            print("Reached last page.")
            break

        next_button.click()
        page_number += 1
        time.sleep(2) # Keep the sleep to be polite to the server

    except Exception as e:
        print(f"Error occurred: {e}")
        break

driver.quit()

print(f"Scraping finished. Data is safe in {filename}")
