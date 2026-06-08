import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
import pickle
import requests
import io
import os

def train_and_save_model():
    # URL to the dataset
    url = "https://raw.githubusercontent.com/Gladiator07/Harvestify/master/Data-processed/crop_recommendation.csv"
    
    print("Downloading dataset...")
    response = requests.get(url)
    if response.status_code == 200:
        df = pd.read_csv(io.StringIO(response.text))
        print("Dataset downloaded successfully.")
        
        # Save dataset locally for reference
        df.to_csv("crop_recommendation.csv", index=False)
        
        # Features and target
        X = df[['N', 'P', 'K', 'temperature', 'humidity', 'ph', 'rainfall']]
        y = df['label']
        
        # Train Random Forest Classifier
        print("Training Random Forest Classifier...")
        rf = RandomForestClassifier(n_estimators=100, random_state=42)
        rf.fit(X, y)
        
        # Save the model
        model_path = os.path.join("Recommender", "crop_predictor.pkl")
        with open(model_path, 'wb') as f:
            pickle.dump(rf, f)
        print(f"Model saved to {model_path}")
        
        # Save label encoders/names if needed (optional since we predict directly strings)
        # But for convenience, let's just use the model as is.
    else:
        print(f"Failed to download dataset. Status code: {response.status_code}")

if __name__ == "__main__":
    train_and_save_model()
