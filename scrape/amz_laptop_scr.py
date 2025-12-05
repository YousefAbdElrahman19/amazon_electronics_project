from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
import pandas as pd
import time

def scrape_amazon_laptops(pages=7):
    options = Options()
    options.add_argument("--start-maximized")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument(
        "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    )
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)

    links = []              # Only store links in step 1
    titles, prices = [], [] # Full title + price taken from product page
    total_ratings_list, offer_percentage_list = [], []

    # NEW BASE URL FOR LAPTOPS
    base_url = "https://www.amazon.eg/-/en/s?k=amazon+laptops&page={}&language=en"

    # Step 1: Scrape listing pages (only collect links)
    for page in range(1, pages + 1):
        url = base_url.format(page)
        print(f"📄 Scraping listing page {page}: {url}")
        driver.get(url)
        time.sleep(1)

        products = driver.find_elements(By.XPATH, "//div[@data-component-type='s-search-result']")

        for product in products:
            try:
                link = product.find_element(By.TAG_NAME, "a").get_attribute("href")
            except:
                link = None

            if link:
                links.append(link)

    print("🔍 Scraping each laptop page for FULL model name...")

    # Step 2: Open each product page and extract REAL info
    for i, link in enumerate(links, start=1):
        print(f"➡️  Product {i}/{len(links)}")
        driver.get(link)
        time.sleep(.25)

        # FULL MODEL NAME
        try:
            full_title = driver.find_element(By.ID, "productTitle").text.strip()
        except:
            full_title = None

        # PRICE
        try:
            price = driver.find_element(
                By.XPATH, "//span[@class='a-price-whole']"
            ).text
        except:
            price = None

        # TOTAL RATINGS
        try:
            total_ratings = driver.find_element(
                By.ID, "acrCustomerReviewText"
            ).text.replace("ratings", "").replace("rating", "").strip()
        except:
            total_ratings = None

        # OFFER %
        try:
            offer_percentage = driver.find_element(
                By.XPATH, "//span[contains(@class,'savingsPercentage')]"
            ).text
        except:
            offer_percentage = None

        titles.append(full_title)
        prices.append(price)
        total_ratings_list.append(total_ratings)
        offer_percentage_list.append(offer_percentage)

    driver.quit()

    # Build DataFrame
    df = pd.DataFrame({
        "Model Name": titles,
        "Price": prices,
        "Link": links,
        "Total Ratings": total_ratings_list,
        "Offer %": offer_percentage_list,
    })

    df.drop_duplicates(subset=["Model Name", "Link"], inplace=True)

    return df


if __name__ == "__main__":

    df = scrape_amazon_laptops(pages=7)
    df.to_csv("amazon_laptops_full.csv", index=False, encoding="utf-8-sig")
    print(f"✅ Data saved in amazon_laptops_full.csv, total unique items: {len(df)}")
    print(df)
