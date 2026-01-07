#!/usr/bin/env python3
"""
Resource Readiness & Workload Planning System
Author: Kamil Nazaruk

Usage:
    python main.py --demo                    # Run with generated sample data
    python main.py --file personnel.csv      # Analyze your own personnel data
"""

import argparse
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.models.readiness_model import ReadinessCalculator
from src.utils import generate_sample_personnel_data, generate_shift_schedule


def run_demo():
    """Run demonstration with generated sample data."""
    print("\n" + "="*75)
    print("RESOURCE READINESS & WORKLOAD PLANNING - DEMO MODE")
    print("="*75 + "\n")

    # Generate sample personnel data
    data_path = "data/raw/sample_personnel_data.csv"
    personnel_df = generate_sample_personnel_data(n_personnel=50, days=30, output_path=data_path)

    print("\n[*] Initializing Readiness Calculator...")
    calculator = ReadinessCalculator()

    print("\n[*] Calculating readiness scores for all personnel...")
    readiness_results = calculator.calculate_readiness(personnel_df)

    print("\n" + "="*75)
    print("READINESS ANALYSIS RESULTS")
    print("="*75)

    # Current readiness (most recent day)
    latest_date = personnel_df['date'].max()
    latest_data = readiness_results[readiness_results['date'] == latest_date]

    print(f"\n📊 Current Readiness Status (as of {latest_date}):")
    print(f"   Total Personnel: {len(latest_data)}")
    print(f"   Average Readiness Score: {latest_data['readiness_score'].mean():.2%}")
    print(f"   Personnel Ready (>75%): {(latest_data['readiness_score'] > 0.75).sum()} ({(latest_data['readiness_score'] > 0.75).sum()/len(latest_data)*100:.1f}%)")
    print(f"   Personnel At Risk (<60%): {(latest_data['readiness_score'] < 0.60).sum()} ({(latest_data['readiness_score'] < 0.60).sum()/len(latest_data)*100:.1f}%)")

    # Readiness category breakdown
    print(f"\n📈 Readiness Category Breakdown:")
    category_counts = latest_data['readiness_category'].value_counts()
    for category in ['Excellent', 'Good', 'Fair', 'Poor', 'Critical']:
        count = category_counts.get(category, 0)
        print(f"   {category:12s}: {count:3d} personnel ({count/len(latest_data)*100:5.1f}%)")

    # Component analysis
    print(f"\n🔍 Component Analysis (Average Scores):")
    print(f"   Availability: {latest_data['availability'].mean():.2%}")
    print(f"   Training:     {latest_data['training'].mean():.2%}")
    print(f"   Equipment:    {latest_data['equipment'].mean():.2%}")
    print(f"   Rest:         {latest_data['rest'].mean():.2%}")
    print(f"   Experience:   {latest_data['experience'].mean():.2%}")

    # Workload analysis
    print(f"\n⏰ Workload Analysis:")
    total_hours = personnel_df['hours_worked'].sum()
    total_overtime = personnel_df['overtime_hours'].sum()
    avg_hours_per_day = personnel_df.groupby('personnel_id')['hours_worked'].mean().mean()

    print(f"   Total Hours Worked (30 days): {total_hours:,}")
    print(f"   Total Overtime Hours: {total_overtime:,} ({total_overtime/total_hours*100:.1f}% of total)")
    print(f"   Average Hours/Person/Day: {avg_hours_per_day:.1f}")

    # Top and bottom performers
    print(f"\n🏆 Top 5 Most Ready Personnel:")
    top_5 = latest_data.nlargest(5, 'readiness_score')[['personnel_id', 'role', 'readiness_score', 'readiness_category']]
    for idx, row in top_5.iterrows():
        print(f"   {row['personnel_id']}: {row['readiness_score']:.1%} ({row['readiness_category']}) - {row['role']}")

    print(f"\n⚠️  Bottom 5 Personnel (Need Attention):")
    bottom_5 = latest_data.nsmallest(5, 'readiness_score')[['personnel_id', 'role', 'readiness_score', 'readiness_category']]
    for idx, row in bottom_5.iterrows():
        print(f"   {row['personnel_id']}: {row['readiness_score']:.1%} ({row['readiness_category']}) - {row['role']}")

    # Time series analysis
    print(f"\n📉 Readiness Trend Analysis (Past 30 Days):")
    daily_avg = readiness_results.groupby('date')['readiness_score'].mean()
    trend_start = daily_avg.iloc[0]
    trend_end = daily_avg.iloc[-1]
    trend_change = trend_end - trend_start

    print(f"   Starting Readiness: {trend_start:.2%}")
    print(f"   Ending Readiness:   {trend_end:.2%}")
    print(f"   Overall Change:     {trend_change:+.2%} {'📈' if trend_change > 0 else '📉' if trend_change < 0 else '➡️'}")

    # Scenario simulation
    print(f"\n🎯 Scenario Simulation:")
    print(f"   If we reduce overtime by 50%:")
    reduced_overtime = total_overtime * 0.5
    cost_savings = (total_overtime - reduced_overtime) * 50  # $50/hour
    print(f"      Overtime reduction: {total_overtime - reduced_overtime:.0f} hours")
    print(f"      Estimated cost savings: ${cost_savings:,.0f}")

    # Save results
    output_path = "data/processed/readiness_analysis.csv"
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    readiness_results.to_csv(output_path, index=False)

    print(f"\n[+] Full analysis results saved to: {output_path}")
    print(f"[+] Demo complete!\n")
    print("="*75 + "\n")


def run_analysis(filepath):
    """Run analysis on user-provided personnel data."""
    print("\n" + "="*75)
    print("RESOURCE READINESS & WORKLOAD PLANNING")
    print("="*75 + "\n")

    if not Path(filepath).exists():
        print(f"[!] Error: File '{filepath}' not found!")
        sys.exit(1)

    import pandas as pd
    print(f"[*] Loading personnel data from {filepath}...")
    personnel_df = pd.read_csv(filepath)
    print(f"[+] Loaded {len(personnel_df):,} records")

    print("\n[*] Initializing Readiness Calculator...")
    calculator = ReadinessCalculator()

    print("[*] Calculating readiness scores...")
    readiness_results = calculator.calculate_readiness(personnel_df)

    # Display summary
    latest_date = personnel_df['date'].max()
    latest_data = readiness_results[readiness_results['date'] == latest_date]

    print(f"\n📊 Current Readiness Summary:")
    print(f"   Average Readiness Score: {latest_data['readiness_score'].mean():.2%}")
    print(f"   Personnel Ready (>75%): {(latest_data['readiness_score'] > 0.75).sum()}")

    # Save results
    output_path = "data/processed/readiness_analysis.csv"
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    readiness_results.to_csv(output_path, index=False)

    print(f"\n[+] Analysis results saved to: {output_path}")
    print("[+] Analysis complete!\n")


def main():
    parser = argparse.ArgumentParser(
        description="Resource Readiness & Workload Planning System",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --demo              # Run with sample data
  python main.py --file data.csv     # Analyze your own data
        """
    )

    parser.add_argument('--demo', action='store_true',
                        help='Run demonstration with generated sample data')
    parser.add_argument('--file', type=str,
                        help='Path to personnel data CSV file')

    args = parser.parse_args()

    # Ensure data directories exist
    Path("data/raw").mkdir(parents=True, exist_ok=True)
    Path("data/processed").mkdir(parents=True, exist_ok=True)

    if args.demo:
        run_demo()
    elif args.file:
        run_analysis(args.file)
    else:
        parser.print_help()
        print("\n[!] Error: Please specify --demo or --file <path>")
        sys.exit(1)


if __name__ == "__main__":
    main()
