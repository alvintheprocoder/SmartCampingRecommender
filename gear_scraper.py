from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
import csv
import time

def scrape_decathlon_malaysia(query="camping"):
    base_url = "https://www.decathlon.my"
    url = f"{base_url}/search?query={query}"

    print(f"🔍 Scraping products for query: '{query}' ...")

    # Start Chrome
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))
    driver.get(url)

    # Wait until products appear (use up to 15 seconds)
    try:
        WebDriverWait(driver, 15).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "a[href*='/p/']"))
        )
    except:
        print("⚠️  Timeout: Products not found on the page.")
        driver.quit()
        return

    # Scroll down to load more products
    driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
    time.sleep(3)

    html = driver.page_source
    driver.quit()

    soup = BeautifulSoup(html, "html.parser")

    items = []
    for product in soup.select("a[href*='/p/']"):
        name = product.get("title") or product.get_text(strip=True)
        price_el = product.find_next("span", string=lambda s: s and "RM" in s)
        price = price_el.get_text(strip=True) if price_el else "N/A"
        link = base_url + product.get("href")

        if name:
            items.append([name, price, link])

    # Save results
    output_file = f"{query}_gear.csv"
    with open(output_file, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Name", "Price", "Link"])
        writer.writerows(items)

    print(f"✅ Scraped {len(items)} items and saved to {output_file}")

if __name__ == "__main__":
    scrape_decathlon_malaysia("camping")
