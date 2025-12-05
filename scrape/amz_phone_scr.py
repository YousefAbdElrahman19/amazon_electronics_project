from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
import pandas as pd
import time

def scrape_amazon(pages=20):  # pages=1 for test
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

    base_url = "https://www.amazon.eg/-/en/s?i=electronics&rh=n%3A21832883031&s=popularity-rank&fs=true&page={}&language=en"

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

    df = scrape_amazon(pages=20)
    df.to_csv("amazon_phones.csv", index=False, encoding="utf-8-sig")
    print(f"✅ Data saved in amazon_phones_ratings.csv, total unique items: {len(df)}")
    print(df)
