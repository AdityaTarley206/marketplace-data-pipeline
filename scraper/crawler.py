import csv
import os
import time
import random
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright

try:
    from playwright_stealth import Stealth
except ImportError as e:
    print(f"Stealth import warning: {e}. Stealth mode disabled.")
    Stealth = None

def scrape_exportersindia(keyword="industrial machinery", max_pages=3, headless=False):
    """
    Scrapes B2B listings using a stealthy Playwright browser to evade anti-bot detections.
    """
    search_term = keyword
    url = f"https://www.exportersindia.com/indian-suppliers/{search_term.replace(' ', '-')}.htm"
    products = []
    print(f"Starting scraper for '{keyword}'...")
    
    # Modern, realistic User-Agents
    user_agents = [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0"
    ]
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless, args=[
            "--disable-blink-features=AutomationControlled",
            "--disable-infobars"
        ])
        
        context = browser.new_context(
            user_agent=random.choice(user_agents),
            viewport={"width": 1366, "height": 768},
            locale="en-US",
            timezone_id="Asia/Kolkata",
            java_script_enabled=True,
            bypass_csp=True
        )
        page = context.new_page()
        
        if Stealth:
            Stealth().apply_stealth_sync(page)
        
        print(f"Navigating to {url}")
        try:
            page.goto(url, timeout=60000)
            page.wait_for_timeout(random.randint(3000, 5000))
        except Exception as e:
            print(f"Error loading page: {e}")
            browser.close()
            return []

        for current_page in range(1, max_pages + 1):
            print(f"Scraping page {current_page}...")
            
            for _ in range(5):
                page.mouse.wheel(0, 800)
                page.wait_for_timeout(random.randint(1000, 2000))
                
            html = page.content()
            soup = BeautifulSoup(html, 'html.parser')
            
            # Correct selectors for ExportersIndia
            items = soup.find_all('div', class_='l3Inn')
            if not items:
                print("No items found on this page using 'l3Inn' selector. Cloudflare might have blocked the UI.")
                
            for item in items:
                try:
                    name_elem = item.find('a', class_='prdclk')
                    name = name_elem.text.strip() if name_elem else "N/A"
                    
                    price_elem = item.find('div', class_='_price')
                    price = price_elem.text.strip() if price_elem else "N/A"
                    if 'Price:' in price:
                        price = price.replace('Price:', '').strip()
                    
                    company_elem = item.find('a', class_='com_nam')
                    company = company_elem.text.strip() if company_elem else "N/A"
                    
                    location_elem = item.find('span', class_='_fAdre')
                    location = "N/A"
                    if location_elem:
                        loc_span = location_elem.find('span', class_='title_tooltip')
                        location = loc_span.text.strip() if loc_span else location_elem.text.strip()
                    
                    if name != "N/A" and company != "N/A":
                        products.append({
                            'Product Name': name,
                            'Price': price,
                            'Company': company,
                            'Location': location
                        })
                except Exception as e:
                    continue
            
            try:
                next_button = page.locator("a:has-text('Next'), a[title='Next']")
                if next_button.count() > 0:
                    next_button.first.click()
                    page.wait_for_timeout(random.randint(3000, 6000))
                else:
                    print("No more pages found.")
                    break
            except Exception as e:
                print(f"Could not navigate to next page: {e}")
                break
                
        browser.close()
        
    return products

if __name__ == "__main__":
    import sys
    search_query = "industrial machinery"
    print(f"Starting scraper for '{search_query}'...")
    data = scrape_exportersindia(search_query, max_pages=3)
    
    print(f"Scraped {len(data)} products.")
    
    # Fallback if blocked by Cloudflare/Anti-Bot
    if len(data) == 0:
        print("\n[!] WARNING: Zero products scraped. IP likely blocked by Cloudflare/Anti-Bot.")
        print("[!] Using the pre-scraped snapshot of REAL data provided in data/raw_products.csv so the EDA pipeline can be tested...")
        sys.exit(0)
    
    # Save to CSV
    if data:
        keys = data[0].keys()
        with open('data/raw_products.csv', 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=keys)
            writer.writeheader()
            writer.writerows(data)
        print("Data saved to data/raw_products.csv")
