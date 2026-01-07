"""
Utility functions for resource readiness planning
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from pathlib import Path


def generate_sample_personnel_data(n_personnel=50, days=30, output_path=None):
    """
    Generate synthetic personnel readiness data for demonstration.

    Args:
        n_personnel (int): Number of personnel to generate
        days (int): Number of days of historical data
        output_path (str): Path to save CSV file (optional)

    Returns:
        pd.DataFrame: Generated personnel data with readiness metrics
    """
    print(f"[*] Generating sample data for {n_personnel} personnel over {days} days...")
    np.random.seed(42)

    personnel_ids = [f"P{i:03d}" for i in range(1, n_personnel+1)]

    # Generate base personnel attributes
    personnel_data = []

    for pid in personnel_ids:
        # Assign roles
        role = np.random.choice(['Operator', 'Specialist', 'Supervisor', 'Manager'],
                               p=[0.5, 0.3, 0.15, 0.05])

        # Base skill levels
        base_skill = np.random.uniform(0.6, 0.95)

        # Generate daily readiness metrics for past N days
        for day in range(days):
            date = (datetime.now() - timedelta(days=days-day)).date()

            # Readiness components (0-1 scale)
            availability = np.random.beta(9, 1)  # Most people highly available
            training = min(1.0, base_skill + np.random.normal(0, 0.05))
            equipment = np.random.beta(8, 2)  # Equipment mostly ready
            rest = np.random.beta(5, 2)  # Rest varies more
            experience = min(1.0, base_skill + np.random.uniform(-0.1, 0.1))

            # Add some fatigue patterns
            if day % 7 in [5, 6]:  # Weekends - better rest
                rest = min(1.0, rest + 0.15)

            # Occasional unavailability
            if np.random.random() < 0.05:
                availability = np.random.uniform(0, 0.3)
                rest = np.random.uniform(0.3, 0.6)

            # Hours worked
            if availability > 0.8:
                hours_worked = np.random.randint(6, 12)
            elif availability > 0.5:
                hours_worked = np.random.randint(2, 6)
            else:
                hours_worked = 0

            # Overtime
            overtime_hours = max(0, hours_worked - 8)

            personnel_data.append({
                'personnel_id': pid,
                'date': date,
                'role': role,
                'availability': round(availability, 3),
                'training': round(training, 3),
                'equipment': round(equipment, 3),
                'rest': round(rest, 3),
                'experience': round(experience, 3),
                'hours_worked': hours_worked,
                'overtime_hours': overtime_hours,
                'on_duty': int(availability > 0.7)
            })

    df = pd.DataFrame(personnel_data)

    print(f"[+] Generated {len(df):,} records ({n_personnel} personnel × {days} days)")
    print(f"    Average availability: {df['availability'].mean():.2%}")
    print(f"    Average hours/day: {df['hours_worked'].mean():.1f}")
    print(f"    Total overtime hours: {df['overtime_hours'].sum():.0f}")

    # Save if path provided
    if output_path:
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(output_path, index=False)
        print(f"[+] Saved to {output_path}")

    return df


def generate_shift_schedule(n_personnel=50, days=7, output_path=None):
    """
    Generate sample shift schedule.

    Args:
        n_personnel (int): Number of personnel
        days (int): Number of days to schedule
        output_path (str): Path to save CSV

    Returns:
        pd.DataFrame: Shift schedule
    """
    print(f"\n[*] Generating shift schedule for {n_personnel} personnel over {days} days...")
    np.random.seed(42)

    personnel_ids = [f"P{i:03d}" for i in range(1, n_personnel+1)]
    shifts = ['Day', 'Evening', 'Night', 'Off']

    schedule = []
    for day in range(days):
        date = (datetime.now() + timedelta(days=day)).date()

        for pid in personnel_ids:
            # Ensure reasonable distribution
            shift = np.random.choice(shifts, p=[0.35, 0.25, 0.15, 0.25])

            schedule.append({
                'personnel_id': pid,
                'date': date,
                'shift': shift,
                'start_time': '08:00' if shift == 'Day' else '16:00' if shift == 'Evening' else '00:00' if shift == 'Night' else None,
                'end_time': '16:00' if shift == 'Day' else '00:00' if shift == 'Evening' else '08:00' if shift == 'Night' else None,
                'hours': 8 if shift != 'Off' else 0
            })

    df = pd.DataFrame(schedule)

    print(f"[+] Generated {len(df):,} shift assignments")
    print(f"    Shift distribution:")
    for shift in shifts:
        count = (df['shift'] == shift).sum()
        print(f"      - {shift}: {count} ({count/len(df)*100:.1f}%)")

    if output_path:
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(output_path, index=False)
        print(f"[+] Saved to {output_path}")

    return df
