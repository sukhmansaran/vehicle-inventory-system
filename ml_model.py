"""Machine learning model for price prediction."""
import pickle
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from xgboost import XGBRegressor
from database import Vehicle
from sqlalchemy.orm import Session


class PricePredictionModel:
    """ML model for vehicle price prediction."""
    
    def __init__(self):
        self.model = None
        self.label_encoders = {}
        self.feature_columns = ['year', 'mileage', 'fuel_type', 'transmission', 'model']
        self.metrics = {}
    
    def prepare_data(self, vehicles):
        """Prepare data for training."""
        df = pd.DataFrame([{
            'year': v.year,
            'mileage': v.mileage,
            'fuel_type': v.fuel_type,
            'transmission': v.transmission,
            'model': v.model,
            'price': v.price
        } for v in vehicles])
        
        # Drop rows with missing critical values
        df = df.dropna(subset=['price', 'year', 'mileage'])
        
        # Fill missing categorical values
        df['fuel_type'] = df['fuel_type'].fillna('Unknown')
        df['transmission'] = df['transmission'].fillna('Unknown')
        df['model'] = df['model'].fillna('Unknown')
        
        return df
    
    def encode_features(self, df, fit=False):
        """Encode categorical features."""
        df_encoded = df.copy()
        
        categorical_cols = ['fuel_type', 'transmission', 'model']
        
        for col in categorical_cols:
            if fit:
                self.label_encoders[col] = LabelEncoder()
                df_encoded[col] = self.label_encoders[col].fit_transform(df[col].astype(str))
            else:
                if col in self.label_encoders:
                    # Handle unseen labels
                    le = self.label_encoders[col]
                    df_encoded[col] = df[col].astype(str).apply(
                        lambda x: le.transform([x])[0] if x in le.classes_ else -1
                    )
        
        return df_encoded

    def train(self, db: Session):
        """Train the price prediction model."""
        # Get active vehicles with prices
        vehicles = db.query(Vehicle).filter(
            Vehicle.status == 'active',
            Vehicle.price.isnot(None),
            Vehicle.price > 0
        ).all()
        
        if len(vehicles) < 10:
            print("Not enough data to train model")
            return False
        
        # Prepare data
        df = self.prepare_data(vehicles)
        
        if len(df) < 10:
            print("Not enough valid data after cleaning")
            return False
        
        # Encode features
        df_encoded = self.encode_features(df, fit=True)
        
        # Split features and target
        X = df_encoded[self.feature_columns]
        y = df_encoded['price']
        
        # Train-test split
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        
        # Train XGBoost model
        self.model = XGBRegressor(
            n_estimators=100,
            learning_rate=0.1,
            max_depth=5,
            random_state=42
        )
        
        self.model.fit(X_train, y_train)
        
        # Evaluate
        y_pred = self.model.predict(X_test)
        
        self.metrics = {
            'mae': mean_absolute_error(y_test, y_pred),
            'rmse': np.sqrt(mean_squared_error(y_test, y_pred)),
            'r2_score': r2_score(y_test, y_pred)
        }
        
        print(f"Model trained - MAE: {self.metrics['mae']:.2f}, RMSE: {self.metrics['rmse']:.2f}, R²: {self.metrics['r2_score']:.4f}")
        
        return True
    
    def predict(self, vehicle_data):
        """Predict price for a single vehicle."""
        if not self.model:
            return None
        
        df = pd.DataFrame([vehicle_data])
        df_encoded = self.encode_features(df, fit=False)
        
        X = df_encoded[self.feature_columns]
        prediction = self.model.predict(X)[0]
        
        return float(prediction)
    
    def predict_all(self, db: Session):
        """Predict prices for all active vehicles."""
        if not self.model:
            print("Model not trained")
            return
        
        vehicles = db.query(Vehicle).filter(Vehicle.status == 'active').all()
        
        for vehicle in vehicles:
            try:
                vehicle_data = {
                    'year': vehicle.year or 2020,
                    'mileage': vehicle.mileage or 50000,
                    'fuel_type': vehicle.fuel_type or 'Unknown',
                    'transmission': vehicle.transmission or 'Unknown',
                    'model': vehicle.model or 'Unknown'
                }
                
                predicted_price = self.predict(vehicle_data)
                vehicle.predicted_price = predicted_price
                
            except Exception as e:
                print(f"Error predicting for VIN {vehicle.vin}: {e}")
        
        db.commit()
        print(f"Predictions updated for {len(vehicles)} vehicles")
    
    def save_model(self, filepath='model.pkl'):
        """Save model to file."""
        with open(filepath, 'wb') as f:
            pickle.dump({
                'model': self.model,
                'label_encoders': self.label_encoders,
                'metrics': self.metrics
            }, f)
    
    def load_model(self, filepath='model.pkl'):
        """Load model from file."""
        try:
            with open(filepath, 'rb') as f:
                data = pickle.load(f)
                self.model = data['model']
                self.label_encoders = data['label_encoders']
                self.metrics = data.get('metrics', {})
            return True
        except FileNotFoundError:
            return False
