"""Train TravelWise AI tabular ML models from the supplied travel dataset."""
from pathlib import Path
import json
import warnings
import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor, IsolationForest
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.cluster import KMeans
from sklearn.neighbors import NearestNeighbors
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split

warnings.filterwarnings('ignore')
ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'data' / 'Travel details dataset.xls'
MODEL_DIR = ROOT / 'models'
MODEL_DIR.mkdir(exist_ok=True)
FEATURES = ['Destination','Start Year','Start Month','Start Day','End Year','End Month','End Day',
            'Duration (days)','Traveler age','Traveler gender','Traveler nationality',
            'Accommodation type','Transportation type']
CATEGORICAL = ['Destination','Traveler gender','Traveler nationality','Accommodation type','Transportation type']
NUMERIC = [c for c in FEATURES if c not in CATEGORICAL]

def load_data():
    # The provided .xls file is CSV text, as verified from its contents.
    try:
        df = pd.read_csv(DATA)
    except (UnicodeDecodeError, pd.errors.ParserError):
        df = pd.read_excel(DATA)
    required = ['Destination','Start date','End date','Duration (days)','Traveler age',
                'Traveler gender','Traveler nationality','Accommodation type','Accommodation cost',
                'Transportation type','Transportation cost']
    missing = sorted(set(required)-set(df.columns))
    if missing:
        raise ValueError(f'Dataset is missing required columns: {missing}')
    for col in ['Start date','End date']:
        df[col] = pd.to_datetime(df[col], errors='coerce')
    for prefix, col in [('Start','Start date'),('End','End date')]:
        df[f'{prefix} Year'] = df[col].dt.year
        df[f'{prefix} Month'] = df[col].dt.month
        df[f'{prefix} Day'] = df[col].dt.day
    for col in ['Accommodation cost','Transportation cost','Duration (days)','Traveler age']:
        df[col] = pd.to_numeric(df[col].astype(str).str.replace(',','',regex=False).str.replace('$','',regex=False), errors='coerce')
    df['Duration (days)'] = df['Duration (days)'].fillna((df['End date']-df['Start date']).dt.days)
    df = df.replace([np.inf,-np.inf],np.nan)
    return df

def main():
    df = load_data()
    df = df.dropna(subset=['Destination']).copy()
    X = df[FEATURES].copy()
    pre = ColumnTransformer([
        ('cat', Pipeline([('imputer',SimpleImputer(strategy='most_frequent')),
                          ('onehot',OneHotEncoder(handle_unknown='ignore'))]), CATEGORICAL),
        ('num', Pipeline([('imputer',SimpleImputer(strategy='median'))]), NUMERIC)
    ])
    metrics = {'dataset_rows': int(len(df)), 'features': FEATURES, 'models': {}}
    for target, artifact in [('Accommodation cost','accommodation_model.joblib'),
                             ('Transportation cost','transportation_model.joblib')]:
        valid = df[target].notna()
        X_t, y = X.loc[valid], df.loc[valid,target]
        if len(y) < 8:
            raise ValueError(f'Not enough valid rows to train {target}: {len(y)}')
        X_train, X_test, y_train, y_test = train_test_split(X_t,y,test_size=0.2,random_state=42)
        pipe = Pipeline([('preprocessor',pre),('model',RandomForestRegressor(
            n_estimators=350, min_samples_leaf=2, random_state=42, n_jobs=-1))])
        pipe.fit(X_train,y_train)
        pred = pipe.predict(X_test)
        metrics['models'][target] = {
            'mae': float(mean_absolute_error(y_test,pred)),
            'rmse': float(np.sqrt(mean_squared_error(y_test,pred))),
            'r2': float(r2_score(y_test,pred)) if len(y_test)>1 else None,
            'train_rows': int(len(X_train)), 'test_rows': int(len(X_test))
        }
        # Refit on all available rows for the deployed artifact.
        pipe.fit(X_t,y)
        joblib.dump(pipe, MODEL_DIR/artifact)

    # Destination profile KNN: one row per destination, aggregated historical cost/duration.
    profile = df.groupby('Destination').agg(
        accommodation_mean=('Accommodation cost','mean'),
        transport_mean=('Transportation cost','mean'),
        duration_mean=('Duration (days)','mean'),
        traveler_age_mean=('Traveler age','mean'),
        trip_count=('Destination','size')
    ).reset_index().fillna(0)
    profile_features = profile.drop(columns=['Destination']).astype(float)
    scaler = StandardScaler().fit(profile_features)
    scaled = scaler.transform(profile_features)
    nn = NearestNeighbors(n_neighbors=min(6,len(profile)), metric='euclidean').fit(scaled)
    joblib.dump({'profile':profile,'scaler':scaler,'neighbors':nn,'feature_columns':list(profile_features.columns)}, MODEL_DIR/'destination_knn.joblib')

    # KMeans clusters destination cost profiles, if enough distinct destinations exist.
    if len(profile) >= 3:
        k = min(3,len(profile))
        km = KMeans(n_clusters=k, random_state=42, n_init=10).fit(scaled)
        profile['cluster'] = km.labels_.astype(int)
        joblib.dump({'profile':profile,'scaler':scaler,'model':km,'feature_columns':list(profile_features.columns)}, MODEL_DIR/'destination_clusters.joblib')

    # Anomaly model trained on observed numeric cost and duration patterns.
    anomaly = df[['Accommodation cost','Transportation cost','Duration (days)']].copy()
    anomaly = anomaly.fillna(anomaly.median(numeric_only=True))
    anomaly_pipe = Pipeline([('scaler',StandardScaler()),('model',IsolationForest(
        n_estimators=250, contamination='auto', random_state=42))])
    anomaly_pipe.fit(anomaly)
    joblib.dump(anomaly_pipe, MODEL_DIR/'expense_anomaly.joblib')

    metrics['destination_count'] = int(len(profile))
    metrics['landmark_model'] = 'Not trained: landmark_images dataset was not supplied.'
    (MODEL_DIR/'training_metrics.json').write_text(json.dumps(metrics,indent=2),encoding='utf-8')
    print(json.dumps(metrics,indent=2))
    print('\nSaved tabular ML artifacts to:', MODEL_DIR)

if __name__ == '__main__':
    main()
