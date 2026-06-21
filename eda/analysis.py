import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os
import re

def clean_price(price_str):
    if pd.isna(price_str) or price_str == "N/A" or "Ask Price" in price_str:
        return None
    
    # Remove everything except numbers and decimal points
    # Prices might be '₹ 15,000/ Piece', '1.5 Lakh/ Unit', etc.
    price_str = price_str.lower()
    
    # Convert Lakh to actual numbers if applicable
    multiplier = 1
    if 'lakh' in price_str:
        multiplier = 100000
    elif 'crore' in price_str:
        multiplier = 10000000
        
    cleaned = re.sub(r'[^\d.]', '', price_str)
    try:
        if cleaned:
            # Handle cases where multiple decimal points exist by taking the first valid float
            # A simplistic approach for this challenge
            return float(cleaned) * multiplier
    except ValueError:
        pass
        
    return None

def run_analysis():
    print("Starting EDA...")
    
    # Check if raw data exists
    input_path = 'data/raw_products.csv'
    if not os.path.exists(input_path):
        print(f"Error: Could not find '{input_path}'. Run the scraper first.")
        return
        
    df = pd.read_csv(input_path)
    print(f"Loaded {len(df)} records from {input_path}")
    
    # Clean the data
    print("Cleaning data...")
    df['Cleaned Price (INR)'] = df['Price'].apply(clean_price)
    
    # Basic EDA: Summary Statistics
    summary = df.describe(include='all').to_string()
    
    # Save summary to text file
    with open('results/summary_statistics.txt', 'w', encoding='utf-8') as f:
        f.write("Slooze Challenge: Data Engineering - EDA Summary\n")
        f.write("="*50 + "\n\n")
        f.write(summary)
        f.write("\n\n")
        
        # Missing values
        f.write("Missing Values:\n")
        f.write(df.isnull().sum().to_string())
        f.write("\n\n")
        
        # Top locations
        f.write("Top 5 Locations:\n")
        f.write(df['Location'].value_counts().head(5).to_string())
        
    print("Summary statistics saved to results/summary_statistics.txt")
    
    # Generate Visualizations
    print("Generating visualizations...")
    sns.set_theme(style="whitegrid")
    
    # 1. Price Distribution
    plt.figure(figsize=(10, 6))
    sns.histplot(df['Cleaned Price (INR)'].dropna(), bins=20, kde=True, color="skyblue")
    plt.title('Distribution of Product Prices (INR)')
    plt.xlabel('Price (INR)')
    plt.ylabel('Frequency')
    # Use logarithmic scale if prices vary wildly (which they often do for machinery)
    if not df['Cleaned Price (INR)'].dropna().empty and df['Cleaned Price (INR)'].max() > 100000:
        plt.xscale('log')
        plt.title('Distribution of Product Prices (INR) - Log Scale')
    plt.tight_layout()
    plt.savefig('results/price_distribution.png')
    plt.close()
    
    # 2. Top Locations by Supplier Count
    plt.figure(figsize=(12, 6))
    top_locations = df['Location'].value_counts().head(10)
    sns.barplot(x=top_locations.values, y=top_locations.index, palette="viridis")
    plt.title('Top 10 Supplier Locations')
    plt.xlabel('Number of Products/Suppliers')
    plt.ylabel('Location')
    plt.tight_layout()
    plt.savefig('results/top_locations.png')
    plt.close()
    
    print("Visualizations saved to the 'results' directory.")
    print("EDA Complete!")

if __name__ == "__main__":
    run_analysis()
