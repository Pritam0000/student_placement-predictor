"""
Data Preprocessing Module for Student Placement Prediction
Author: BTech Final Year Project
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
import joblib

class DataPreprocessor:
    """Handle all data preprocessing tasks"""

    def __init__(self, data_path='placementdata.csv'):
        self.data_path = data_path
        self.scaler = StandardScaler()
        self.label_encoders = {}
        self.df = None
        self.X_train = None
        self.X_test = None
        self.y_train = None
        self.y_test = None

    def load_data(self):
        """Load dataset from CSV"""
        self.df = pd.read_csv(self.data_path)
        print(f"Data loaded successfully: {self.df.shape}")
        return self.df

    def explore_data(self):
        """Generate basic statistics and info"""
        if self.df is None:
            self.load_data()

        stats = {
            'shape': self.df.shape,
            'columns': list(self.df.columns),
            'missing_values': self.df.isnull().sum().to_dict(),
            'data_types': self.df.dtypes.to_dict(),
            'target_distribution': self.df['PlacementStatus'].value_counts().to_dict(),
            'numerical_summary': self.df.describe().to_dict()
        }
        return stats

    def encode_features(self):
        """Encode categorical features"""
        if self.df is None:
            self.load_data()

        # Create a copy to avoid modifying original
        df_processed = self.df.copy()

        # Encode binary categorical features
        binary_features = ['ExtracurricularActivities', 'PlacementTraining']
        for feature in binary_features:
            le = LabelEncoder()
            df_processed[feature] = le.fit_transform(df_processed[feature])
            self.label_encoders[feature] = le

        # Encode target variable
        le_target = LabelEncoder()
        df_processed['PlacementStatus'] = le_target.fit_transform(df_processed['PlacementStatus'])
        self.label_encoders['PlacementStatus'] = le_target

        return df_processed

    def prepare_features(self, df_processed):
        """Prepare features for model training"""
        # Drop StudentID as it's not a feature
        feature_columns = [col for col in df_processed.columns
                          if col not in ['StudentID', 'PlacementStatus']]

        X = df_processed[feature_columns]
        y = df_processed['PlacementStatus']

        return X, y

    def split_data(self, test_size=0.2, random_state=42):
        """Split data into train and test sets"""
        df_processed = self.encode_features()
        X, y = self.prepare_features(df_processed)

        self.X_train, self.X_test, self.y_train, self.y_test = train_test_split(
            X, y, test_size=test_size, random_state=random_state, stratify=y
        )

        print(f"Training set: {self.X_train.shape}")
        print(f"Test set: {self.X_test.shape}")

        return self.X_train, self.X_test, self.y_train, self.y_test

    def scale_features(self, X_train=None, X_test=None):
        """Scale numerical features"""
        if X_train is None:
            X_train = self.X_train
        if X_test is None:
            X_test = self.X_test

        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)

        # Convert back to DataFrame to preserve column names
        X_train_scaled = pd.DataFrame(X_train_scaled, columns=X_train.columns, index=X_train.index)
        X_test_scaled = pd.DataFrame(X_test_scaled, columns=X_test.columns, index=X_test.index)

        return X_train_scaled, X_test_scaled

    def get_feature_names(self):
        """Get list of feature names"""
        if self.X_train is not None:
            return list(self.X_train.columns)
        return None

    def save_preprocessor(self, path='models/preprocessor.pkl'):
        """Save scaler and encoders"""
        joblib.dump({
            'scaler': self.scaler,
            'label_encoders': self.label_encoders,
            'feature_names': self.get_feature_names()
        }, path)
        print(f"Preprocessor saved to {path}")

    def load_preprocessor(self, path='models/preprocessor.pkl'):
        """Load scaler and encoders"""
        data = joblib.load(path)
        self.scaler = data['scaler']
        self.label_encoders = data['label_encoders']
        print(f"Preprocessor loaded from {path}")
        return data


def preprocess_single_input(input_data, preprocessor_path='models/preprocessor.pkl'):
    """
    Preprocess a single input for prediction

    Args:
        input_data: dict with feature values
        preprocessor_path: path to saved preprocessor

    Returns:
        Scaled feature array ready for prediction
    """
    # Load preprocessor
    preprocessor = joblib.load(preprocessor_path)
    scaler = preprocessor['scaler']
    label_encoders = preprocessor['label_encoders']
    feature_names = preprocessor['feature_names']

    # Create DataFrame from input
    df_input = pd.DataFrame([input_data])

    # Encode categorical features
    for feature in ['ExtracurricularActivities', 'PlacementTraining']:
        if feature in df_input.columns:
            df_input[feature] = label_encoders[feature].transform(df_input[feature])

    # Ensure correct column order
    df_input = df_input[feature_names]

    # Scale features
    input_scaled = scaler.transform(df_input)

    return input_scaled


if __name__ == "__main__":
    # Test the preprocessor
    preprocessor = DataPreprocessor()
    preprocessor.load_data()

    print("\n=== Data Exploration ===")
    stats = preprocessor.explore_data()
    print(f"Dataset shape: {stats['shape']}")
    print(f"Target distribution: {stats['target_distribution']}")

    print("\n=== Splitting Data ===")
    X_train, X_test, y_train, y_test = preprocessor.split_data()

    print("\n=== Scaling Features ===")
    X_train_scaled, X_test_scaled = preprocessor.scale_features()
    print(f"Scaled training set shape: {X_train_scaled.shape}")

    print("\n=== Feature Names ===")
    print(preprocessor.get_feature_names())
