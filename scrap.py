import csv
import time
import os
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager

# 1. Setup WebDriver
options = webdriver.ChromeOptions()
driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
wait = WebDriverWait(driver, 30)

# CSV Configuration
csv_file = 'india_code_data.csv'
fields = ["Act ID", "Act Number", "Enactment Date", "Act Year", "Short Title", "Long Title", "Link"]

# Create CSV and write header if it doesn't exist
if not os.path.isfile(csv_file):
    with open(csv_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()

def scrape_law_details(law_url):
    """Navigates to an act page, clicks Actdetails, and extracts data."""
    driver.get(law_url)
    data = {"Link": law_url}
    
    try:
        # Click the 'Actdetails' tab
        act_tab = wait.until(EC.element_to_be_clickable((By.XPATH, "//a[contains(text(), 'Actdetails')]")))
        act_tab.click()
        
        # Wait until the value is no longer empty to fix the "" strings issue
        wait.until(lambda d: d.find_element(By.CLASS_NAME, "metadataFieldValue").text.strip() != "")

        search_labels = {
            "Act ID": "Act ID:",
            "Act Number": "Act Number:",
            "Enactment Date": "Enactment Date:",
            "Act Year": "Act Year:",
            "Short Title": "Short Title:",
            "Long Title": "Long Title:"
        }
        
        print(f"\n--- Results for: {law_url} ---")
        print(f"{'FIELD':<20} | {'VALUE'}")
        print("-" * 60)

        for key, label in search_labels.items():
            try:
                # Find the label and then the following value cell
                xpath = f"//td[contains(@class, 'metadataFieldLabel') and contains(., '{label}')]/following-sibling::td"
                val = driver.find_element(By.XPATH, xpath).text.strip()
                data[key] = val if val else "N/A"
            except NoSuchElementException:
                data[key] = "N/A"
            
            # Print side-by-side for verification
            print(f"{key:<20} | {data[key]}")
                
        # Save this single row to CSV immediately
        with open(csv_file, 'a', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fields)
            writer.writerow(data)

    except Exception as e:
        print(f"      [!] Error: {e}")
        
    return data

# --- MAIN EXECUTION ---
base_url = "https://www.indiacode.nic.in/handle/123456789/2517/browse?type=actyear&order=DESC&rpp=40"

try:
    driver.get(base_url)

    # Find all year links
    years_xpath = "/html/body/main/div/div/div/div[2]/div[2]/ul/li/a"
    wait.until(EC.presence_of_all_elements_located((By.XPATH, years_xpath)))
    year_urls = [el.get_attribute("href") for el in driver.find_elements(By.XPATH, years_xpath)]
    
    print(f"Found {len(year_urls)} year folders.")

    for year_url in year_urls:
        print(f"\n>>> PROCESSING YEAR: {year_url}")
        driver.get(year_url)
        
        # Get 'View' links
        wait.until(EC.presence_of_element_located((By.CLASS_NAME, "table-hover")))
        view_links = [a.get_attribute("href") for a in driver.find_elements(By.XPATH, "//td[4]/a")]
        
        for link in view_links:
            scrape_law_details(link)
            time.sleep(1) # Delay to be polite to the server

finally:
    driver.quit()
    print(f"\nScraping complete. Data saved to {csv_file}")