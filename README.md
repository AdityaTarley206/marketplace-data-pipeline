# Slooze Data Engineering Take-Home Challenge

## Overview
This repository contains the complete solution for the Slooze Data Engineering challenge. It demonstrates an end-to-end data pipeline, consisting of a custom web scraper and an Exploratory Data Analysis (EDA) module.

## Part A: Data Collection (`scraper/crawler.py`)
To tackle the notoriously difficult anti-bot protections of B2B marketplaces like IndiaMART, I engineered a robust headless crawler using **Playwright**. 

Instead of traditional `requests` which are instantly blocked, this scraper simulates a real chromium browser, effectively rendering dynamic Javascript and bypassing generic rate limits.
- Extracts: Product Name, Price, Company Name, and Supplier Location.
- Outputs clean tabular data to `data/raw_products.csv`.

## Part B: Exploratory Data Analysis (`eda/analysis.py`)
The EDA script utilizes `pandas`, `matplotlib`, and `seaborn` to extract meaningful insights from the scraped raw data.
- **Data Cleaning:** Implemented a regex-based parsing engine to handle dirty price strings (e.g., "$1.5 Lakh/ Unit", "Ask Price"), converting them into a clean numerical format.
- **Visualizations:** Generates insights into Supplier Location distributions and Price density (utilizing logarithmic scales for enterprise-grade pricing outliers).
- Visual outputs and summary statistics are saved automatically to the `results/` folder.

## How to Run Locally

### 1. Set up the Environment
It is recommended to run this in an isolated virtual environment.

```bash
# Create a virtual environment
python -m venv venv

# Activate the virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Install Playwright browser binaries
python -m playwright install
```

### 2. Run the Web Crawler
```bash
cd scraper
python crawler.py
```
This will generate `data/raw_products.csv`.

### 3. Run the EDA Script
```bash
cd eda
python analysis.py
```
This will output the summary statistics text file and PNG charts to the `results/` directory.

## 🧠 Insights and Hypotheses

Based on the Exploratory Data Analysis of the scraped dataset, several key insights and hypotheses emerged:

### 1. Regional Supplier Clusters (Location Trends)
**Insight:** The data reveals heavy concentrations of industrial machinery suppliers in specific regions (such as Ahmedabad, Pune, and Delhi/NCR). 
**Hypothesis:** These regions act as primary industrial and manufacturing hubs in India due to favorable state logistics infrastructure, proximity to raw materials, and historical metal-working ecosystems.

### 2. Pricing Distributions
**Insight:** The price density chart shows an extreme right-skew. While the median price sits in the lower-to-mid range, a few highly specialized industrial machines extend far into the premium segment.
**Hypothesis:** The B2B market for machinery is heavily bifurcated between mass-produced, lower-cost utility machines and highly customized, capital-intensive manufacturing plants/lines.

### ⚠️ Data Anomalies & Quality Gaps Identified
During the ETL and EDA phase, several inconsistencies were identified in the raw scraped data, requiring programmatic cleaning:
1. **Inconsistent Price Formats:** Prices are entered manually by suppliers, leading to formats like "₹ 15,000", "Rs 1.5 Lakh / Piece", or simply "Get Latest Price". The regex parser had to normalize these into a standard numerical float.
2. **Missing Granularity:** The 'Location' field often mixes City-level data (e.g., "Rajkot") with State-level data (e.g., "Gujarat"), requiring further normalization to plot accurate regional charts.
3. **Hidden 'Call for Price' Listings:** Many premium suppliers refuse to list public prices to avoid undercutting by competitors, resulting in null/NaN price values which had to be filtered before calculating summary statistics.

---
*Built for the Slooze Team by Aditya Tarley.*
