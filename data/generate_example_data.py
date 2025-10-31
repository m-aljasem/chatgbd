"""Generate example GBD-style dataset."""

import pandas as pd
import numpy as np

np.random.seed(42)

# Define dimensions
years = list(range(1990, 2021))
locations = ['Iran', 'Syria', 'Iraq', 'Lebanon', 'Jordan', 'Egypt', 'Saudi Arabia']
causes = [
    'Cardiovascular diseases',
    'Respiratory infections',
    'Diabetes',
    'Neoplasms',
    'Lower respiratory infections',
    'Stroke',
    'Ischemic heart disease'
]
measures = ['Deaths', 'DALYs', 'YLDs', 'YLLs']

# Generate data
data = []
for y in years:
    for loc in locations:
        for c in causes:
            for m in measures:
                # Add some trend over time
                base_value = np.random.uniform(1000, 50000)
                trend = (y - 1990) * (np.random.uniform(-200, 500))
                value = max(0, base_value + trend)
                
                data.append({
                    'year': y,
                    'location': loc,
                    'cause': c,
                    'measure': m,
                    'value': round(value, 2),
                    'age': 'All ages',
                    'sex': 'Both'
                })

df = pd.DataFrame(data)

# Write to the same directory as this script
import os
script_dir = os.path.dirname(os.path.abspath(__file__))
output_path = os.path.join(script_dir, 'example_gbd.csv')

df.to_csv(output_path, index=False)
print(f'Created {output_path} with {len(df)} rows')
print(f'Columns: {list(df.columns)}')
print(f'Sample:\n{df.head()}')

