# 01_generate_data.py
import numpy as np
import pandas as pd
import os

def generate_sales_data(n_rows=400000, output_file='sales_data.csv'):
    """
    Generate synthetic sales dataset
    """
    print(f"[INFO] Generating {n_rows} rows of synthetic sales data...")
    
    np.random.seed(42)
    
    transaction_id = np.arange(1, n_rows + 1)
    customer_id = np.random.randint(1, 20000, size=n_rows)
    product_id = np.random.randint(1, 500, size=n_rows)
    
    categories = ['Electronics', 'Clothing', 'Home', 'Books', 'Toys']
    category = np.random.choice(categories, size=n_rows, p=[0.3, 0.25, 0.2, 0.15, 0.1])
    
    price = np.random.uniform(5, 500, size=n_rows).round(2)
    quantity = np.random.randint(1, 10, size=n_rows)
    
    # Generate dates across 3 months
    dates = pd.date_range(start='2025-01-01', end='2025-03-31', freq='min')
    purchase_date = np.random.choice(dates, size=n_rows)
    
    # Add some seasonality: weekends have more sales
    weekend_boost = np.where(pd.to_datetime(purchase_date).dayofweek >= 5, 1.5, 1)
    quantity = (quantity * weekend_boost).astype(int)
    quantity = np.maximum(quantity, 1)  # ensure at least 1
    
    cities = ['Tehran', 'Mashhad', 'Isfahan', 'Shiraz', 'Tabriz', 'Karaj', 'Shiraz']
    city_weights = [0.35, 0.2, 0.15, 0.1, 0.1, 0.05, 0.05]
    city = np.random.choice(cities, size=n_rows, p=city_weights)
    
    df = pd.DataFrame({
        'transaction_id': transaction_id,
        'customer_id': customer_id,
        'product_id': product_id,
        'category': category,
        'price': price,
        'quantity': quantity,
        'purchase_date': purchase_date,
        'city': city
    })
    
    # Save to CSV
    df.to_csv(output_file, index=False)
    print(f"[SUCCESS] Data saved to {output_file}")
    print(f"[INFO] File size: {os.path.getsize(output_file) / 1024 / 1024:.2f} MB")
    
    return df

def generate_customer_data(n_customers=20000, output_file='customer_info.csv'):
    """
    Generate customer info for join operations
    """
    print(f"\n[INFO] Generating customer data for {n_customers} customers...")
    
    customer_id = np.arange(1, n_customers + 1)
    segments = ['Gold', 'Silver', 'Bronze']
    segment_weights = [0.15, 0.35, 0.5]
    customer_segment = np.random.choice(segments, size=n_customers, p=segment_weights)
    
    cities = ['Tehran', 'Mashhad', 'Isfahan', 'Shiraz', 'Tabriz']
    customer_city = np.random.choice(cities, size=n_customers)
    
    df = pd.DataFrame({
        'customer_id': customer_id,
        'customer_segment': customer_segment,
        'customer_city': customer_city,
        'registration_date': pd.date_range(start='2024-01-01', periods=n_customers, freq='H')
    })
    
    df.to_csv(output_file, index=False)
    print(f"[SUCCESS] Customer data saved to {output_file}")
    
    return df

if __name__ == "__main__":
    # Create results directory if not exists
    os.makedirs('results', exist_ok=True)
    
    # Generate data
    generate_sales_data(n_rows=400000)
    generate_customer_data()
    
    print("\n[READY] Data generation complete! You can now run test files.")