# 03_test_polars.py
import polars as pl
import time
import json
import os
import psutil
from datetime import datetime

def get_memory_usage():
    process = psutil.Process(os.getpid())
    return process.memory_info().rss / 1024 / 1024

def test_polars(sales_file='sales_data.csv', customer_file='customer_info.csv'):
    """
    Test Polars performance with all required operations
    """
    print("\n" + "="*60)
    print("TESTING POLARS")
    print("="*60)
    
    results = {
        'library': 'Polars',
        'timestamp': datetime.now().isoformat(),
        'operations': {}
    }
    
    # 1. Load data
    print("\n[1/6] Loading data...")
    mem_before = get_memory_usage()
    start = time.time()
    
    sales_df = pl.read_csv(sales_file, try_parse_dates=True)
    customer_df = pl.read_csv(customer_file, try_parse_dates=True)
    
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
    sales_df = sales_df.with_columns((pl.col('price') * pl.col('quantity')).alias('total_price'))
    calc_time = time.time() - start
    
    results['operations']['calculate_total_price'] = {
        'time_seconds': round(calc_time, 4)
    }
    print(f"   Calculation time: {calc_time:.4f}s")
    
    # 3. Group by category - total sales
    print("\n[3/6] Grouping by category...")
    start = time.time()
    category_sales = sales_df.group_by('category').agg(pl.col('total_price').sum())
    group_time = time.time() - start
    
    results['operations']['groupby_category'] = {
        'time_seconds': round(group_time, 4),
        'result_sample': category_sales.head().to_dict(as_series=False)
    }
    print(f"   Group time: {group_time:.4f}s")
    
    # 4. Top 10 customers
    print("\n[4/6] Finding top 10 customers...")
    start = time.time()
    top_customers = (sales_df.group_by('customer_id')
                      .agg(pl.col('total_price').sum())
                      .sort('total_price', descending=True)
                      .head(10))
    top_time = time.time() - start
    
    results['operations']['top_10_customers'] = {
        'time_seconds': round(top_time, 4),
        'result': top_customers.to_dict(as_series=False)
    }
    print(f"   Top customers time: {top_time:.4f}s")
    
    # 5. Average daily sales
    print("\n[5/6] Calculating average daily sales...")
    start = time.time()
    daily_avg = (sales_df.group_by('purchase_date')
                  .agg(pl.col('total_price').sum())
                  .select(pl.col('total_price').mean())
                  .item())
    daily_time = time.time() - start
    
    results['operations']['avg_daily_sales'] = {
        'time_seconds': round(daily_time, 4),
        'result': round(daily_avg, 2)
    }
    print(f"   Daily avg time: {daily_time:.4f}s, Result: {daily_avg:.2f}")
    
    # 6. Filter: Tehran + price > 200
    print("\n[6/6] Filtering transactions...")
    start = time.time()
    filtered = sales_df.filter((pl.col('city') == 'Tehran') & (pl.col('price') > 200))
    filter_time = time.time() - start
    
    results['operations']['filter_tehran_high_price'] = {
        'time_seconds': round(filter_time, 4),
        'result_count': filtered.height
    }
    print(f"   Filter time: {filter_time:.4f}s, Found: {filtered.height} records")
    
    # 7. Join with customer data
    print("\n[7/7] Performing join operation...")
    start = time.time()
    merged = sales_df.join(customer_df, on='customer_id', how='left')
    join_time = time.time() - start
    
    results['operations']['join_customer_data'] = {
        'time_seconds': round(join_time, 4),
        'result_shape': merged.shape
    }
    print(f"   Join time: {join_time:.4f}s, Result shape: {merged.shape}")
    
    # Total time
    total_time = sum([op['time_seconds'] for op in results['operations'].values()])
    results['total_time_seconds'] = round(total_time, 4)
    
    print(f"\n[SUMMARY] Polars total time: {total_time:.4f} seconds")
    
    # Save results
    os.makedirs('results', exist_ok=True)
    with open('results/polars_results.json', 'w') as f:
        json.dump(results, f, indent=2, default=str)
    
    print("[SAVED] Results saved to results/polars_results.json")
    
    return results

if __name__ == "__main__":
    test_polars()