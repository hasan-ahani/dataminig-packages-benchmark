# 02_test_pandas.py
import pandas as pd
import time
import json
import os
import psutil
from datetime import datetime

def get_memory_usage():
    process = psutil.Process(os.getpid())
    return process.memory_info().rss / 1024 / 1024

def test_pandas(sales_file='sales_data.csv', customer_file='customer_info.csv'):
    """
    Test Pandas performance with all required operations
    """
    print("\n" + "="*60)
    print("TESTING PANDAS")
    print("="*60)
    
    results = {
        'library': 'Pandas',
        'timestamp': datetime.now().isoformat(),
        'operations': {}
    }
    
    # 1. Load data
    print("\n[1/6] Loading data...")
    mem_before = get_memory_usage()
    start = time.time()
    
    sales_df = pd.read_csv(sales_file, parse_dates=['purchase_date'])
    customer_df = pd.read_csv(customer_file, parse_dates=['registration_date'])
    
    load_time = time.time() - start
    mem_after = get_memory_usage()
    
    results['operations']['load_data'] = {
        'time_seconds': round(load_time, 4),
        'memory_mb': round(mem_after - mem_before, 2)
    }
    print(f"   Load time: {load_time:.4f}s, Memory: {mem_after - mem_before:.2f} MB")
    
    # 2. Calculate total price
    print("\n[2/6] Calculating total price...")
    start = time.time()
    sales_df['total_price'] = sales_df['price'] * sales_df['quantity']
    calc_time = time.time() - start
    
    results['operations']['calculate_total_price'] = {
        'time_seconds': round(calc_time, 4)
    }
    print(f"   Calculation time: {calc_time:.4f}s")
    
    # 3. Group by category - total sales
    print("\n[3/6] Grouping by category...")
    start = time.time()
    category_sales = sales_df.groupby('category')['total_price'].sum().reset_index()
    group_time = time.time() - start
    
    results['operations']['groupby_category'] = {
        'time_seconds': round(group_time, 4),
        'result_sample': category_sales.head().to_dict()
    }
    print(f"   Group time: {group_time:.4f}s")
    
    # 4. Top 10 customers
    print("\n[4/6] Finding top 10 customers...")
    start = time.time()
    top_customers = sales_df.groupby('customer_id')['total_price'].sum().nlargest(10).reset_index()
    top_time = time.time() - start
    
    results['operations']['top_10_customers'] = {
        'time_seconds': round(top_time, 4),
        'result': top_customers.to_dict()
    }
    print(f"   Top customers time: {top_time:.4f}s")
    
    # 5. Average daily sales
    print("\n[5/6] Calculating average daily sales...")
    start = time.time()
    daily_sales = sales_df.groupby('purchase_date')['total_price'].sum()
    daily_avg = daily_sales.mean()
    daily_time = time.time() - start
    
    results['operations']['avg_daily_sales'] = {
        'time_seconds': round(daily_time, 4),
        'result': round(daily_avg, 2)
    }
    print(f"   Daily avg time: {daily_time:.4f}s, Result: {daily_avg:.2f}")
    
    # 6. Filter: Tehran + price > 200
    print("\n[6/6] Filtering transactions...")
    start = time.time()
    filtered = sales_df[(sales_df['city'] == 'Tehran') & (sales_df['price'] > 200)]
    filter_time = time.time() - start
    
    results['operations']['filter_tehran_high_price'] = {
        'time_seconds': round(filter_time, 4),
        'result_count': len(filtered)
    }
    print(f"   Filter time: {filter_time:.4f}s, Found: {len(filtered)} records")
    
    # 7. Join with customer data
    print("\n[7/7] Performing join operation...")
    start = time.time()
    merged = sales_df.merge(customer_df, on='customer_id', how='left')
    join_time = time.time() - start
    
    results['operations']['join_customer_data'] = {
        'time_seconds': round(join_time, 4),
        'result_shape': merged.shape
    }
    print(f"   Join time: {join_time:.4f}s, Result shape: {merged.shape}")
    
    # Total time
    total_time = sum([op['time_seconds'] for op in results['operations'].values()])
    results['total_time_seconds'] = round(total_time, 4)
    
    print(f"\n[SUMMARY] Pandas total time: {total_time:.4f} seconds")
    
    # Save results
    os.makedirs('results', exist_ok=True)
    with open('results/pandas_results.json', 'w') as f:
        json.dump(results, f, indent=2)
    
    print("[SAVED] Results saved to results/pandas_results.json")
    
    return results

if __name__ == "__main__":
    test_pandas()