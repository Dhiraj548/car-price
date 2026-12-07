
from flask import Blueprint, render_template, request, session, redirect
import pickle
import pandas as pd
import os
import json

main = Blueprint('main', __name__)

BASE_DIR = os.path.dirname(os.path.dirname(__file__))

model = pickle.load(open(os.path.join(BASE_DIR, 'model', 'model.pkl'), 'rb'))
company_encoder = pickle.load(open(os.path.join(BASE_DIR, 'model', 'company_encoder.pkl'), 'rb'))
fuel_encoder = pickle.load(open(os.path.join(BASE_DIR, 'model', 'fuel_encoder.pkl'), 'rb'))
df = pd.read_csv(os.path.join(BASE_DIR, 'data', 'quikr_car.csv'))

companies = sorted(df['company'].dropna().unique())
fuel_types = sorted(df['fuel_type'].dropna().unique())

def clean_data():
    clean_df = df[df['Price'] != 'Ask For Price'].copy()

    clean_df['Price'] = clean_df['Price'].astype(str).str.replace(',', '', regex=True).astype(int)

    clean_df = clean_df[clean_df['year'].astype(str).str.isnumeric()]
    clean_df['year'] = clean_df['year'].astype(int)

    clean_df = clean_df[clean_df['kms_driven'].astype(str).str.contains('kms', na=False)]
    clean_df['kms_driven'] = clean_df['kms_driven'].astype(str).str.replace(',', '', regex=True)
    clean_df['kms_driven'] = clean_df['kms_driven'].str.split().str[0].astype(int)

    clean_df = clean_df.dropna()

    return clean_df

@main.route('/')
def home():
    if 'user' not in session:
        return redirect('/login')

    clean_df = clean_data()

    return render_template(
        'index.html',
        companies=companies,
        fuel_types=fuel_types,
        prediction_text=None,
        total_cars=len(clean_df),
        avg_price=int(clean_df['Price'].mean()),
        max_price=int(clean_df['Price'].max()),
        year=json.dumps(clean_df['year'].tolist()),
        price=json.dumps(clean_df['Price'].tolist()),
        kms=json.dumps(clean_df['kms_driven'].tolist()),
        fuel_labels=json.dumps(clean_df['fuel_type'].value_counts().index.tolist()),
        fuel_values=json.dumps(clean_df['fuel_type'].value_counts().values.tolist())
    )

@main.route('/predict', methods=['POST'])
def predict():
    if 'user' not in session:
        return redirect('/login')

    company = request.form['company']
    year = int(request.form['year'])
    kms = int(request.form['kms'])
    fuel = request.form['fuel']

    company_encoded = company_encoder.transform([company])[0]
    fuel_encoded = fuel_encoder.transform([fuel])[0]

    input_df = pd.DataFrame(
        [[company_encoded, year, kms, fuel_encoded]],
        columns=['company_encoded', 'year', 'kms_driven', 'fuel_encoded']
    )

    prediction = int(model.predict(input_df)[0])

    clean_df = clean_data()

    return render_template(
        'index.html',
        prediction_text=f"Estimated Price: ₹{prediction:,}",
        companies=companies,
        fuel_types=fuel_types,
        total_cars=len(clean_df),
        avg_price=int(clean_df['Price'].mean()),
        max_price=int(clean_df['Price'].max()),
        year=json.dumps(clean_df['year'].tolist()),
        price=json.dumps(clean_df['Price'].tolist()),
        kms=json.dumps(clean_df['kms_driven'].tolist()),
        fuel_labels=json.dumps(clean_df['fuel_type'].value_counts().index.tolist()),
        fuel_values=json.dumps(clean_df['fuel_type'].value_counts().values.tolist())
    )
