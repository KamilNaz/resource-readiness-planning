"""
Resource Readiness Calculator
Author: Kamil Nazaruk
Description: Calculate individual and team readiness scores based on multiple KPIs
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')


class ReadinessCalculator:
    """
    Calculate readiness scores for personnel and teams.

    Readiness Model:
    - Availability (30%)
    - Training Level (25%)
    - Equipment Status (20%)
    - Rest Status (15%)
    - Experience (10%)
    """

    def __init__(self):
        """Initialize readiness calculator with default weights."""
        self.weights = {
            'availability': 0.30,
            'training': 0.25,
            'equipment': 0.20,
            'rest': 0.15,
            'experience': 0.10
        }

        print("[*] Readiness Calculator Initialized")
        print(f"[*] Scoring Weights: {self.weights}")

    def load_personnel(self, filepath):
        """
        Load personnel data from CSV.

        Args:
            filepath (str): Path to personnel CSV file

        Returns:
            pd.DataFrame: Personnel data
        """
        print(f"[*] Loading personnel data from {filepath}...")

        try:
            df = pd.read_csv(filepath)
            print(f"[+] Loaded {len(df)} personnel records")
            return df
        except FileNotFoundError:
            print("[!] File not found. Generating sample data...")
            return self._generate_sample_data()

    def _generate_sample_data(self, n=100):
        """Generate sample personnel data for demonstration."""
        np.random.seed(42)

        data = {
            'personnel_id': [f"P{i:04d}" for i in range(1, n+1)],
            'name': [f"Person_{i}" for i in range(1, n+1)],
            'rank': np.random.choice(['E1', 'E2', 'E3', 'E4', 'E5', 'E6', 'O1', 'O2', 'O3'], n),
            'position': np.random.choice(['Operator', 'Specialist', 'Leader', 'Support'], n),
            'duty_status': np.random.choice(['Active', 'Leave', 'Medical', 'Training'], n,
                                          p=[0.75, 0.15, 0.05, 0.05]),
            'training_current': np.random.choice([True, False], n, p=[0.85, 0.15]),
            'cert_expiry_days': np.random.randint(-30, 365, n),
            'equipment_status': np.random.choice(['Green', 'Yellow', 'Red'], n,
                                                p=[0.80, 0.15, 0.05]),
            'hours_since_rest': np.random.randint(0, 72, n),
            'consecutive_duty_days': np.random.randint(0, 10, n),
            'years_experience': np.random.exponential(3, n),
            'proficiency_score': np.random.beta(8, 2, n) * 100,
            'last_duty_date': [(datetime.now() - timedelta(days=int(x))).date()
                              for x in np.random.exponential(3, n)]
        }

        df = pd.DataFrame(data)
        print(f"[+] Generated {len(df)} sample personnel records")
        return df

    def calculate_availability_score(self, row):
        """Calculate availability component score (0-100)."""
        status_scores = {
            'Active': 100,
            'Training': 70,
            'Leave': 30,
            'Medical': 10
        }

        base_score = status_scores.get(row['duty_status'], 50)

        # Adjust for medical/legal holds
        if row.get('medical_hold', False):
            base_score = min(base_score, 20)

        return base_score

    def calculate_training_score(self, row):
        """Calculate training level component score (0-100)."""
        score = 0

        # Training currency (40 points)
        if row['training_current']:
            score += 40
        else:
            score += 10

        # Certification status (30 points)
        if row['cert_expiry_days'] > 90:
            score += 30
        elif row['cert_expiry_days'] > 30:
            score += 20
        elif row['cert_expiry_days'] > 0:
            score += 10
        else:
            score += 0  # Expired

        # Proficiency score (30 points)
        score += row['proficiency_score'] * 0.3

        return min(score, 100)

    def calculate_equipment_score(self, row):
        """Calculate equipment status component score (0-100)."""
        equipment_scores = {
            'Green': 100,
            'Yellow': 60,
            'Red': 20
        }

        return equipment_scores.get(row['equipment_status'], 50)

    def calculate_rest_score(self, row):
        """Calculate rest status component score (0-100)."""
        hours = row['hours_since_rest']
        consecutive = row['consecutive_duty_days']

        # Fresh rest: 100 points
        # Degraded rest: exponential decay
        rest_score = 100 * np.exp(-hours / 24)

        # Penalty for consecutive days
        consecutive_penalty = min(consecutive * 5, 40)

        score = max(rest_score - consecutive_penalty, 0)

        return score

    def calculate_experience_score(self, row):
        """Calculate experience component score (0-100)."""
        years = row['years_experience']

        # S-curve for experience value
        # Peaks around 5 years, diminishing returns after
        if years < 0.5:
            score = 30  # Minimal experience
        elif years < 2:
            score = 50 + (years - 0.5) * 20  # Rapid learning
        elif years < 5:
            score = 80 + (years - 2) * 5   # Competent
        elif years < 10:
            score = 95 + (years - 5) * 1   # Expert
        else:
            score = 100  # Master

        return min(score, 100)

    def calculate_individual_readiness(self, row):
        """
        Calculate overall individual readiness score.

        Returns:
            float: Readiness score (0-100)
        """
        components = {
            'availability': self.calculate_availability_score(row),
            'training': self.calculate_training_score(row),
            'equipment': self.calculate_equipment_score(row),
            'rest': self.calculate_rest_score(row),
            'experience': self.calculate_experience_score(row)
        }

        # Weighted sum
        readiness = sum(components[k] * self.weights[k] for k in components)

        return readiness, components

    def calculate_readiness(self, personnel_df):
        """
        Calculate readiness for all personnel.

        Args:
            personnel_df (pd.DataFrame): Personnel data

        Returns:
            dict: Readiness results
        """
        print("\n[*] Calculating individual readiness scores...")

        results = []

        for idx, row in personnel_df.iterrows():
            readiness, components = self.calculate_individual_readiness(row)

            result = {
                'personnel_id': row['personnel_id'],
                'name': row['name'],
                'position': row['position'],
                'readiness_score': readiness,
                **{f'{k}_score': v for k, v in components.items()}
            }

            results.append(result)

        results_df = pd.DataFrame(results)

        # Classify readiness levels
        results_df['readiness_level'] = pd.cut(
            results_df['readiness_score'],
            bins=[0, 50, 70, 85, 100],
            labels=['Not Ready', 'Limited', 'Ready', 'Fully Ready']
        )

        # Team-level aggregations
        team_stats = {
            'total_personnel': len(results_df),
            'team_average': results_df['readiness_score'].mean(),
            'team_median': results_df['readiness_score'].median(),
            'fully_ready': (results_df['readiness_score'] >= 85).sum(),
            'ready': ((results_df['readiness_score'] >= 70) &
                     (results_df['readiness_score'] < 85)).sum(),
            'limited': ((results_df['readiness_score'] >= 50) &
                       (results_df['readiness_score'] < 70)).sum(),
            'not_ready': (results_df['readiness_score'] < 50).sum(),
            'readiness_distribution': results_df['readiness_level'].value_counts().to_dict()
        }

        print(f"\n{'='*60}")
        print(f"TEAM READINESS REPORT")
        print(f"{'='*60}")
        print(f"Total Personnel: {team_stats['total_personnel']}")
        print(f"Average Readiness: {team_stats['team_average']:.1f}%")
        print(f"\nReadiness Distribution:")
        print(f"  Fully Ready (85-100): {team_stats['fully_ready']} ({team_stats['fully_ready']/len(results_df)*100:.1f}%)")
        print(f"  Ready (70-84): {team_stats['ready']} ({team_stats['ready']/len(results_df)*100:.1f}%)")
        print(f"  Limited (50-69): {team_stats['limited']} ({team_stats['limited']/len(results_df)*100:.1f}%)")
        print(f"  Not Ready (<50): {team_stats['not_ready']} ({team_stats['not_ready']/len(results_df)*100:.1f}%)")
        print(f"{'='*60}\n")

        return {
            'individual_scores': results_df,
            'team_stats': team_stats
        }

    def identify_readiness_gaps(self, results):
        """
        Identify personnel with low readiness and root causes.

        Args:
            results (dict): Results from calculate_readiness()

        Returns:
            pd.DataFrame: Gap analysis
        """
        print("[*] Analyzing readiness gaps...")

        df = results['individual_scores']

        # Filter personnel below ready threshold
        gaps = df[df['readiness_score'] < 70].copy()

        if len(gaps) == 0:
            print("[+] No significant readiness gaps identified!")
            return pd.DataFrame()

        # Identify primary limiting factors
        score_cols = [c for c in df.columns if c.endswith('_score') and c != 'readiness_score']

        for idx, row in gaps.iterrows():
            scores = {col.replace('_score', ''): row[col] for col in score_cols}
            primary_gap = min(scores, key=scores.get)
            gaps.loc[idx, 'primary_gap'] = primary_gap
            gaps.loc[idx, 'gap_score'] = scores[primary_gap]

        print(f"\n[!] Found {len(gaps)} personnel with readiness gaps:")
        print(f"\nPrimary Gap Factors:")
        print(gaps['primary_gap'].value_counts())

        return gaps

    def generate_recommendations(self, gaps_df):
        """
        Generate actionable recommendations to improve readiness.

        Args:
            gaps_df (pd.DataFrame): Gap analysis from identify_readiness_gaps()

        Returns:
            list: Recommendations
        """
        recommendations = []

        if len(gaps_df) == 0:
            return ["Team readiness is optimal. Maintain current standards."]

        gap_counts = gaps_df['primary_gap'].value_counts()

        for gap_type, count in gap_counts.items():
            if gap_type == 'availability':
                recommendations.append(
                    f"PRIORITY: {count} personnel have availability issues. "
                    f"Review medical/leave status and return-to-duty timelines."
                )
            elif gap_type == 'training':
                recommendations.append(
                    f"URGENT: {count} personnel need training updates. "
                    f"Schedule certification renewals and proficiency training."
                )
            elif gap_type == 'equipment':
                recommendations.append(
                    f"ACTION: {count} personnel have equipment issues. "
                    f"Coordinate with supply for equipment repair/replacement."
                )
            elif gap_type == 'rest':
                recommendations.append(
                    f"CRITICAL: {count} personnel are fatigued. "
                    f"Implement mandatory rest periods and rotation adjustments."
                )
            elif gap_type == 'experience':
                recommendations.append(
                    f"DEVELOP: {count} personnel need experience building. "
                    f"Pair with senior personnel and provide stretch assignments."
                )

        return recommendations


# Example usage
if __name__ == "__main__":
    # Initialize calculator
    calc = ReadinessCalculator()

    # Load or generate personnel data
    personnel = calc.load_personnel('data/personnel.csv')

    # Calculate readiness
    results = calc.calculate_readiness(personnel)

    # Identify gaps
    gaps = calc.identify_readiness_gaps(results)

    # Generate recommendations
    if len(gaps) > 0:
        print(f"\n{'='*60}")
        print(f"RECOMMENDED ACTIONS")
        print(f"{'='*60}")
        recommendations = calc.generate_recommendations(gaps)
        for i, rec in enumerate(recommendations, 1):
            print(f"{i}. {rec}")
        print(f"{'='*60}\n")

    # Top 10 most ready personnel
    print("\n[*] Top 10 Most Ready Personnel:")
    top_ready = results['individual_scores'].nlargest(10, 'readiness_score')
    print(top_ready[['personnel_id', 'name', 'position', 'readiness_score', 'readiness_level']])

    # Bottom 10 least ready personnel
    if len(gaps) > 0:
        print("\n[*] Personnel Needing Attention:")
        bottom = gaps.nsmallest(10, 'readiness_score')
        print(bottom[['personnel_id', 'name', 'position', 'readiness_score', 'primary_gap']])
