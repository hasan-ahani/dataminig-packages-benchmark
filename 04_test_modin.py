# 04_test_modin.py
import time
import json
import os
import psutil
from datetime import datetime

# تنظیم Modin برای استفاده از Dask (برای modin[dask])
# و جلوگیری از خطاهای worker در پایان کار
os.environ["MODIN_ENGINE"] = "dask"
# کاهش تعداد threadها برای جلوگیری از خطاهای همزمانی
os.environ["DASK_NUM_WORKERS"] = "4"
os.environ["DASK_NUM_THREADS"] = "2"

def get_memory_usage():
    process = psutil.Process(os.getpid())
    return process.memory_info().rss / 1024 / 1024

def test_modin(sales_file='sales_data.csv', customer_file='customer_info.csv'):
    """
    Test Modin performance with all required operations
    """
    try:
        import modin.pandas as mpd
        import pandas as pd
        from modin.config import Engine
        print(f"[INFO] Modin Engine: {Engine.get()}")
    except ImportError:
        print("[ERROR] Modin not installed. Install with: pip install modin[dask]")
        return None
    
    print("\n" + "="*60)
    print("TESTING MODIN")
    print("="*60)
    
    results = {
        'library': 'Modin',
        'timestamp': datetime.now().isoformat(),
        'operations': {}
    }
    
    # 1. Load data
    print("\n[1/6] Loading data...")
    mem_before = get_memory_usage()
    start = time.time()
    
    # بارگذاری هر دو فایل با Modin
    sales_df = mpd.read_csv(sales_file, parse_dates=['purchase_date'])
    customer_df = mpd.read_csv(customer_file, parse_dates=['registration_date'])
    
    # تبدیل به pandas فقط برای نمایش اطلاعات (اختیاری)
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
    
    # تبدیل به pandas برای ذخیره در JSON (جلوگیری از FutureWarning)
    category_sales_sample = category_sales.head()
    if hasattr(category_sales_sample, 'to_pandas'):
        category_sales_sample = category_sales_sample.to_pandas()
    
    results['operations']['groupby_category'] = {
        'time_seconds': round(group_time, 4),
        'result_sample': category_sales_sample.to_dict(orient='records')
    }
    print(f"   Group time: {group_time:.4f}s")
    
    # 4. Top 10 customers
    print("\n[4/6] Finding top 10 customers...")
    start = time.time()
    top_customers = sales_df.groupby('customer_id')['total_price'].sum().nlargest(10).reset_index()
    top_time = time.time() - start
    
    # تبدیل به pandas برای ذخیره در JSON
    if hasattr(top_customers, 'to_pandas'):
        top_customers_pd = top_customers.to_pandas()
    else:
        top_customers_pd = top_customers
    
    results['operations']['top_10_customers'] = {
        'time_seconds': round(top_time, 4),
        'result': top_customers_pd.to_dict(orient='records')
    }
    print(f"   Top customers time: {top_time:.4f}s")
    
    # 5. Average daily sales
    print("\n[5/6] Calculating average daily sales...")
    start = time.time()
    daily_sales = sales_df.groupby('purchase_date')['total_price'].sum()
    daily_avg = daily_sales.mean()
    daily_time = time.time() - start
    
    # تبدیل به مقدار عادی اگر Modin object باشد
    if hasattr(daily_avg, 'compute'):
        daily_avg = daily_avg.compute()
    elif hasattr(daily_avg, 'to_pandas'):
        daily_avg = daily_avg.to_pandas().iloc[0] if len(daily_avg.to_pandas()) > 0 else 0
    
    results['operations']['avg_daily_sales'] = {
        'time_seconds': round(daily_time, 4),
        'result': round(float(daily_avg), 2)
    }
    print(f"   Daily avg time: {daily_time:.4f}s, Result: {daily_avg:.2f}")
    
    # 6. Filter: Tehran + price > 200
    print("\n[6/6] Filtering transactions...")
    start = time.time()
    filtered = sales_df[(sales_df['city'] == 'Tehran') & (sales_df['price'] > 200)]
    filter_time = time.time() - start
    
    # گرفتن تعداد رکوردها
    filtered_count = len(filtered)
    if hasattr(filtered_count, 'compute'):
        filtered_count = filtered_count.compute()
    
    results['operations']['filter_tehran_high_price'] = {
        'time_seconds': round(filter_time, 4),
        'result_count': int(filtered_count)
    }
    print(f"   Filter time: {filter_time:.4f}s, Found: {filtered_count} records")
    
    # 7. Join with customer data
    print("\n[7/7] Performing join operation...")
    start = time.time()
    merged = sales_df.merge(customer_df, on='customer_id', how='left')
    join_time = time.time() - start
    
    # گرفتن shape نتیجه
    merged_shape = merged.shape
    if hasattr(merged_shape, 'compute'):
        merged_shape = merged_shape.compute()
    
    results['operations']['join_customer_data'] = {
        'time_seconds': round(join_time, 4),
        'result_shape': list(merged_shape)
    }
    print(f"   Join time: {join_time:.4f}s, Result shape: {merged_shape}")
    
    # Total time
    total_time = sum([op['time_seconds'] for op in results['operations'].values()])
    results['total_time_seconds'] = round(total_time, 4)
    
    print(f"\n[SUMMARY] Modin total time: {total_time:.4f} seconds")
    
    # Save results
    os.makedirs('results', exist_ok=True)
    with open('results/modin_results.json', 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, default=str, ensure_ascii=False)
    
    print("[SAVED] Results saved to results/modin_results.json")
    
    # پاکسازی و بستن صحیح کلاستر Dask برای جلوگیری از خطاهای worker
    try:
        from distributed import Client
        client = Client.current()
        if client is not None:
            client.close()
            print("[INFO] Dask client closed successfully")
    except:
        pass
    
    return results

if __name__ == "__main__":
    test_modin()