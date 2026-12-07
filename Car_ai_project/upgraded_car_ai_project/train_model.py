import pandas as pd
import pickle
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import LabelEncoder

# Load data
df = pd.read_csv('data/quikr_car.csv')

# Clean data (similar to routes.py)
clean_df = df[df['Price'] != 'Ask For Price'].copy()
clean_df['Price'] = clean_df['Price'].astype(str).str.replace(',', '', regex=True).astype(int)
clean_df = clean_df[clean_df['year'].astype(str).str.isnumeric()]
clean_df['year'] = clean_df['year'].astype(int)
clean_df = clean_df[clean_df['kms_driven'].astype(str).str.contains('kms', na=False)]
clean_df['kms_driven'] = clean_df['kms_driven'].astype(str).str.replace(',', '', regex=True)
clean_df['kms_driven'] = clean_df['kms_driven'].str.split().str[0].astype(int)
clean_df = clean_df.dropna()

# Encode categorical variables
le_company = LabelEncoder()
le_fuel = LabelEncoder()
clean_df['company_encoded'] = le_company.fit_transform(clean_df['company'])
clean_df['fuel_encoded'] = le_fuel.fit_transform(clean_df['fuel_type'])

# Features and target
X = clean_df[['company_encoded', 'year', 'kms_driven', 'fuel_encoded']]
y = clean_df['Price']

# Train model
model = RandomForestRegressor(n_estimators=100, random_state=42)
model.fit(X, y)

# Save model
with open('model/model.pkl', 'wb') as f:
    pickle.dump(model, f)

# Save encoders for prediction
with open('model/company_encoder.pkl', 'wb') as f:
    pickle.dump(le_company, f)

with open('model/fuel_encoder.pkl', 'wb') as f:
    pickle.dump(le_fuel, f)

print("Model trained and saved!")