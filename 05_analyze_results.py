# 05_analyze_results.py
import json
import os
import pandas as pd
import matplotlib.pyplot as plt

def load_results():
    """Load all JSON result files"""
    results = []
    result_files = ['pandas_results.json', 'polars_results.json', 'modin_results.json']
    
    for file in result_files:
        filepath = os.path.join('results', file)
        if os.path.exists(filepath):
            with open(filepath, 'r') as f:
                data = json.load(f)
                results.append(data)
        else:
            print(f"[WARNING] {file} not found. Run tests first.")
    
    return results

def create_comparison_table(results):
    """Create comparison table from results"""
    comparison_data = []
    
    for res in results:
        lib = res['library']
        row = {
            'Library': lib,
            'Total Time (s)': res.get('total_time_seconds', 0)
        }
        
        # Add each operation time
        for op_name, op_data in res['operations'].items():
            if 'time_seconds' in op_data:
                col_name = op_name.replace('_', ' ').title()
                row[col_name] = op_data['time_seconds']
        
        comparison_data.append(row)
    
    df = pd.DataFrame(comparison_data)
    
    # Calculate speedup compared to Pandas
    pandas_total = df[df['Library'] == 'Pandas']['Total Time (s)'].values[0] if 'Pandas' in df['Library'].values else None
    
    if pandas_total:
        df['Speedup vs Pandas'] = df['Total Time (s)'].apply(lambda x: pandas_total / x if x > 0 else 0)
    
    return df

def generate_analysis(df, results):
    """Generate detailed analysis and conclusions"""
    
    print("\n" + "="*70)
    print("FINAL ANALYSIS & CONCLUSIONS")
    print("="*70)
    
    # Find fastest
    fastest = df.loc[df['Total Time (s)'].idxmin(), 'Library']
    fastest_time = df['Total Time (s)'].min()
    
    print(f"\n📊 PERFORMANCE SUMMARY:")
    print(f"   Fastest library: {fastest} ({fastest_time:.4f}s)")
    print(f"\n   Detailed times:")
    for _, row in df.iterrows():
        print(f"   • {row['Library']:10s}: {row['Total Time (s)']:.4f}s", end="")
        if 'Speedup vs Pandas' in df.columns and row['Library'] != 'Pandas':
            print(f" (x{row['Speedup vs Pandas']:.2f} faster than Pandas)")
        else:
            print()
    
    # Answer specific questions
    print("\n" + "="*70)
    print("📝 ANSWERS TO EXERCISE QUESTIONS")
    print("="*70)
    
    # 1. Which library was faster?
    print("\n1️⃣ Which library was faster on this data size (400k rows)?")
    print(f"   → {fastest} was the fastest overall")
    if fastest == 'Polars':
        print("   → Polars is optimized for columnar operations and uses zero-copy techniques")
    elif fastest == 'Modin':
        print("   → Modin distributes work across CPU cores efficiently")
    else:
        print("   → Pandas is simple but not optimized for parallel execution")
    
    # 2. Was speed difference noticeable?
    print("\n2️⃣ Was the speed difference significant?")
    if 'Speedup vs Pandas' in df.columns:
        polars_speedup = df[df['Library'] == 'Polars']['Speedup vs Pandas'].values[0] if 'Polars' in df['Library'].values else 1
        modin_speedup = df[df['Library'] == 'Modin']['Speedup vs Pandas'].values[0] if 'Modin' in df['Library'].values else 1
        
        if polars_speedup > 2 or modin_speedup > 1.5:
            print(f"   → YES, very noticeable! Polars was {polars_speedup:.1f}x faster")
            print("   → Group by and join operations showed the biggest differences")
        else:
            print("   → Not very significant for this data size")
    
    # 3. Polars advantages
    print("\n3️⃣ What are Polars' advantages?")
    print("   • Lazy evaluation - optimizes queries before execution")
    print("   • Apache Arrow backend - zero-copy data sharing")
    print("   • Better memory management")
    print("   • Built for multi-core CPUs by default")
    
    # 4. When is Modin better?
    print("\n4️⃣ When is Modin the better choice?")
    print("   • When data is larger than RAM (multiple GB)")
    print("   • When you have many CPU cores (8+ cores)")
    print("   • When you want pandas-like syntax with distributed computing")
    print("   • Cloud environments with Ray clusters")
    
    # 5. Is Pandas still good for medium data?
    print("\n5️⃣ Is Pandas still a good choice for medium-sized data?")
    print("   • YES, for < 500k rows and simple operations")
    print("   • Easier to debug and more documentation")
    print("   • More compatible with other Python libraries")
    print("   • No extra dependencies")
    print("   • But for production with larger data, consider Polars/Modin")
    
    # Operation-wise analysis
    print("\n" + "="*70)
    print("🔬 OPERATION-WISE ANALYSIS")
    print("="*70)
    
    op_columns = [col for col in df.columns if col not in ['Library', 'Total Time (s)', 'Speedup vs Pandas']]
    for op in op_columns[:5]:  # Show top 5 operations
        best_lib = df.loc[df[op].idxmin(), 'Library']
        best_time = df[op].min()
        print(f"   • {op:30s} → Best: {best_lib:10s} ({best_time:.4f}s)")
    
    # Recommendation
    print("\n" + "="*70)
    print("🎯 FINAL RECOMMENDATION")
    print("="*70)
    
    if fastest == 'Polars':
        print("\n   ✅ GO WITH POLARS IF:")
        print("      - Performance is your priority")
        print("      - Working with 500k+ rows")
        print("      - Need efficient groupby/join operations")
    elif fastest == 'Modin':
        print("\n   ✅ GO WITH MODIN IF:")
        print("      - You have multi-core system")
        print("      - Want pandas syntax but faster")
        print("      - Data size is 1GB+")
    else:
        print("\n   ✅ PANDAS IS FINE FOR:")
        print("      - Learning and prototyping")
        print("      - Small to medium datasets (<500k rows)")
        print("      - When simplicity matters most")

def plot_comparison(df):
    """Create visualization of results"""
    try:
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
        
        # Bar chart for total time
        ax1.bar(df['Library'], df['Total Time (s)'], color=['#FF6B6B', '#4ECDC4', '#45B7D1'])
        ax1.set_title('Total Execution Time by Library', fontsize=14, fontweight='bold')
        ax1.set_ylabel('Time (seconds)')
        ax1.set_xlabel('Library')
        
        # Add value labels on bars
        for i, v in enumerate(df['Total Time (s)']):
            ax1.text(i, v + 0.05, f'{v:.2f}s', ha='center', fontweight='bold')
        
        # Operation comparison (normalized)
        op_cols = [col for col in df.columns if col not in ['Library', 'Total Time (s)', 'Speedup vs Pandas']][:5]
        op_data = df.set_index('Library')[op_cols]
        
        # Normalize for better visualization
        op_data_norm = op_data.div(op_data.max())
        op_data_norm.T.plot(kind='bar', ax=ax2)
        ax2.set_title('Normalized Operation Times (lower is better)', fontsize=14, fontweight='bold')
        ax2.set_ylabel('Normalized Time (0-1)')
        ax2.set_xlabel('Operation')
        ax2.legend(title='Library')
        ax2.set_xticklabels(op_data_norm.columns, rotation=45, ha='right')
        
        plt.tight_layout()
        plt.savefig('results/comparison_chart.png', dpi=100, bbox_inches='tight')
        print("\n[INFO] Chart saved to results/comparison_chart.png")
        
    except Exception as e:
        print(f"[WARNING] Could not create chart: {e}")

def main():
    print("\n" + "="*70)
    print("DATA MINING PROJECT - FINAL ANALYSIS")
    print("Comparing Pandas vs Polars vs Modin")
    print("="*70)
    
    # Load all test results
    results = load_results()
    
    if len(results) < 2:
        print("\n[ERROR] Not enough results found!")
        print("Please run all test files first:")
        print("   python 02_test_pandas.py")
        print("   python 03_test_polars.py")
        print("   python 04_test_modin.py")
        return
    
    # Create comparison table
    df = create_comparison_table(results)
    
    # Save to CSV
    os.makedirs('results', exist_ok=True)
    df.to_csv('results/final_comparison.csv', index=False)
    print("\n[INFO] Comparison table saved to results/final_comparison.csv")
    
    # Display table
    print("\n" + "="*70)
    print("COMPARISON TABLE")
    print("="*70)
    print(df.to_string(index=False))
    
    # Generate analysis
    generate_analysis(df, results)
    
    # Create plot
    plot_comparison(df)
    
    print("\n" + "="*70)
    print("✅ ANALYSIS COMPLETE!")
    print("Check 'results/' folder for all outputs:")
    print("   • pandas_results.json, polars_results.json, modin_results.json")
    print("   • final_comparison.csv")
    print("   • comparison_chart.png")
    print("="*70)

if __name__ == "__main__":
    main()