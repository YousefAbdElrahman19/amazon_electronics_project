# Amazon Electronics Project

Web scraping, cleaning and analysis of electronics listings (laptops, phones and smart TVs) from Amazon Egypt, built with Python, Selenium and Pandas.

## What it does

1. **Scrape** search results and product pages with Selenium. Collected fields: title, price, link, total ratings and offer percentage.
2. **Clean** the raw data with Pandas (`clean.ipynb`), for example turning prices like "4,700" into numbers like 4700.0.
3. **Analyze and visualize** the cleaned data (`Visualization.ipynb`).

## Project structure

```text
scrape/               Selenium scrapers (laptops, phones, smart TVs)
pronze_data/          Raw scraped CSVs
selver_data/          Cleaned CSVs
clean.ipynb           Data cleaning
Visualization.ipynb   Exploration and charts
DF_SUMMARY_OUT        Dataframe summary output
```

## Tech stack

Python, Selenium, Pandas, Jupyter Notebook

## Run a scraper

```bash
pip install selenium webdriver-manager pandas
python scrape/amz_laptop_scr.py
```

The scraper saves its results to a CSV file.
