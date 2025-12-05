from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
import pandas as pd
import time

def scrape_amazon_smart_tv(pages=7):
    options = Options()
    options.add_argument("--start-maximized")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument(
        "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    )
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)

    titles, prices, links = [], [], []
    total_ratings_list, offer_percentage_list = [], []

    # 🔥 NEW BASE URL (Smart TV Search)
    base_url = "https://www.amazon.eg/-/en/s?k=smart+tv&page={}&language=en"

    # Step 1: scrape list pages
    for page in range(1, pages + 1):
        url = base_url.format(page)
        print(f"📄 Scraping page {page}: {url}")
        driver.get(url)
        time.sleep(1)

        products = driver.find_elements(By.XPATH, "//div[@data-component-type='s-search-result']")

        for product in products:
            try:
                title = product.find_element(By.TAG_NAME, "h2").text
                link = product.find_element(By.TAG_NAME, "a").get_attribute("href")
                try:
                    price = product.find_element(
                        By.XPATH, ".//span[@class='a-price-whole']"
                    ).text
                except:
                    price = None
            except:
                title, link, price = None, None, None

            titles.append(title)
            links.append(link)
            prices.append(price)

    print("🔍 Now scraping product pages for rating details...")

    # Step 2: visit each product page
    for link in links:
        driver.get(link)
        time.sleep(.25)

        total_ratings = None
        offer_percentage = None

        # Total Ratings
        try:
            total_ratings = driver.find_element(
                By.ID, "acrCustomerReviewText"
            ).text.replace("ratings", "").replace("rating", "").strip()
        except:
            pass

        # Offer percentage
        try:
            offer_percentage = driver.find_element(
                By.XPATH, "//span[contains(@class,'savingsPercentage')]"
            ).text
        except:
            pass

        total_ratings_list.append(total_ratings)
        offer_percentage_list.append(offer_percentage)

    driver.quit()

    # Build DataFrame
    df = pd.DataFrame({
        "Title": titles,
        "Price": prices,
        "Link": links,
        "Total Ratings": total_ratings_list,
        "Offer %": offer_percentage_list,
    })

    df.drop_duplicates(subset=["Title", "Link"], inplace=True)

    return df


if __name__ == "__main__":

    df = scrape_amazon_smart_tv(pages=7)
    df.to_csv("amazon_smart_tv.csv", index=False, encoding="utf-8-sig")
    print(f"✅ Data saved in amazon_smart_tv.csv, total unique items: {len(df)}")
    print(df)


# For this project, the datasets for Amazon Electronics products (Laptops, Phones, and Smart TVs) were collected using **web scraping** with Python.

# **Libraries used:**
# - `selenium` — to automate browser actions and navigate Amazon product pages.
# - `pandas` — to store the scraped data into CSV files for further processing.
# - `time` — to add delays (`sleep`) between requests to avoid being blocked by Amazon and to ensure pages load completely.

# **Process Overview:**
# 1. Open Amazon product category pages (Laptops, Phones, Smart TVs) using Selenium WebDriver.
# 2. Loop through multiple pages of search results (e.g., first 7 pages per category).
# 3. Extract product details for each item:
#    - `Title`
#    - `Price`
#    - `Link`
#    - `Total Ratings`
#    - `Offer %`
# 4. Add a delay (`time.sleep`) between requests to respect Amazon’s server load and to avoid anti-bot measures.
# 5. Store all collected data in **raw CSV files** in the `bronze` (raw) folder for inspection.
# 6. After collection, the raw data may contain missing values, duplicates, inconsistent formats, or errors (as expected in real-world data), which are addressed in the cleaning notebook.
