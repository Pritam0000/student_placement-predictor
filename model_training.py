"""
Machine Learning Model Training Module
Implements multiple ML algorithms for placement prediction
"""

import pandas as pd
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.svm import SVC
from sklearn.naive_bayes import GaussianNB
from sklearn.tree import DecisionTreeClassifier
from xgboost import XGBClassifier
from sklearn.metrics import (accuracy_score, precision_score, recall_score,
                            f1_score, roc_auc_score, confusion_matrix,
                            classification_report)
from imblearn.over_sampling import SMOTE
import joblib
import os
from data_preprocessing import DataPreprocessor


class PlacementPredictor:
    """Train and evaluate multiple ML models"""

    def __init__(self):
        self.models = {}
        self.results = {}
        self.best_model = None
        self.best_model_name = None

    def initialize_models(self):
        """Initialize all ML models"""
        self.models = {
            'Logistic Regression': LogisticRegression(max_iter=1000, random_state=42),
            'Random Forest': RandomForestClassifier(n_estimators=100, random_state=42),
            'Decision Tree': DecisionTreeClassifier(max_depth=10, random_state=42),
            'SVM': SVC(kernel='rbf', probability=True, random_state=42),
            'Naive Bayes': GaussianNB(),
            'Gradient Boosting': GradientBoostingClassifier(n_estimators=100, random_state=42),
            'XGBoost': XGBClassifier(n_estimators=100, random_state=42, eval_metric='logloss')
        }
        print(f"Initialized {len(self.models)} models")

    def train_models(self, X_train, y_train, use_smote=True):
        """Train all models"""
        if use_smote:
            print("Applying SMOTE for handling class imbalance...")
            smote = SMOTE(random_state=42)
            X_train, y_train = smote.fit_resample(X_train, y_train)
            print(f"After SMOTE: {X_train.shape}")

        if not self.models:
            self.initialize_models()

        print("\n=== Training Models ===")
        for name, model in self.models.items():
            print(f"Training {name}...")
            model.fit(X_train, y_train)
            print(f"✓ {name} trained successfully")

    def evaluate_models(self, X_test, y_test):
        """Evaluate all trained models"""
        print("\n=== Evaluating Models ===")

        for name, model in self.models.items():
            # Predictions
            y_pred = model.predict(X_test)
            y_pred_proba = model.predict_proba(X_test)[:, 1] if hasattr(model, 'predict_proba') else None

            # Calculate metrics
            accuracy = accuracy_score(y_test, y_pred)
            precision = precision_score(y_test, y_pred)
            recall = recall_score(y_test, y_pred)
            f1 = f1_score(y_test, y_pred)
            roc_auc = roc_auc_score(y_test, y_pred_proba) if y_pred_proba is not None else 0

            # Store results
            self.results[name] = {
                'accuracy': accuracy,
                'precision': precision,
                'recall': recall,
                'f1_score': f1,
                'roc_auc': roc_auc,
                'confusion_matrix': confusion_matrix(y_test, y_pred).tolist(),
                'classification_report': classification_report(y_test, y_pred, output_dict=True)
            }

            print(f"\n{name}:")
            print(f"  Accuracy: {accuracy:.4f}")
            print(f"  Precision: {precision:.4f}")
            print(f"  Recall: {recall:.4f}")
            print(f"  F1-Score: {f1:.4f}")
            print(f"  ROC-AUC: {roc_auc:.4f}")

        # Find best model based on F1-score
        best_name = max(self.results.items(), key=lambda x: x[1]['f1_score'])[0]
        self.best_model_name = best_name
        self.best_model = self.models[best_name]
        print(f"\n🏆 Best Model: {best_name} (F1-Score: {self.results[best_name]['f1_score']:.4f})")

        return self.results

    def get_feature_importance(self, feature_names):
        """Get feature importance from tree-based models"""
        importance_data = {}

        for name, model in self.models.items():
            if hasattr(model, 'feature_importances_'):
                importance_data[name] = dict(zip(feature_names, model.feature_importances_))
            elif hasattr(model, 'coef_'):
                # For linear models, use absolute coefficient values
                importance_data[name] = dict(zip(feature_names, np.abs(model.coef_[0])))

        return importance_data

    def save_models(self, output_dir='models'):
        """Save all trained models"""
        os.makedirs(output_dir, exist_ok=True)

        for name, model in self.models.items():
            filename = name.lower().replace(' ', '_') + '.pkl'
            filepath = os.path.join(output_dir, filename)
            joblib.dump(model, filepath)

        # Save best model separately
        if self.best_model:
            joblib.dump(self.best_model, os.path.join(output_dir, 'best_model.pkl'))
            # Save model metadata
            metadata = {
                'best_model_name': self.best_model_name,
                'results': self.results
            }
            joblib.dump(metadata, os.path.join(output_dir, 'model_metadata.pkl'))

        print(f"\n✓ All models saved to {output_dir}/")

    def load_model(self, model_path):
        """Load a specific model"""
        return joblib.load(model_path)

    def predict_single(self, input_features, model=None):
        """Make prediction for a single input"""
        if model is None:
            model = self.best_model

        prediction = model.predict(input_features)[0]
        probability = model.predict_proba(input_features)[0] if hasattr(model, 'predict_proba') else None

        return prediction, probability


def train_and_save_all_models():
    """Complete training pipeline"""
    print("="*70)
    print("STUDENT PLACEMENT PREDICTION - MODEL TRAINING PIPELINE")
    print("="*70)

    # Step 1: Data Preprocessing
    print("\n[1/4] Data Preprocessing...")
    preprocessor = DataPreprocessor()
    preprocessor.load_data()
    X_train, X_test, y_train, y_test = preprocessor.split_data()
    X_train_scaled, X_test_scaled = preprocessor.scale_features()

    # Create models directory
    os.makedirs('models', exist_ok=True)

    # Save preprocessor
    preprocessor.save_preprocessor()

    # Step 2: Model Training
    print("\n[2/4] Model Training...")
    predictor = PlacementPredictor()
    predictor.train_models(X_train_scaled, y_train, use_smote=True)

    # Step 3: Model Evaluation
    print("\n[3/4] Model Evaluation...")
    results = predictor.evaluate_models(X_test_scaled, y_test)

    # Step 4: Save Models
    print("\n[4/4] Saving Models...")
    predictor.save_models()

    # Get feature importance
    feature_names = preprocessor.get_feature_names()
    feature_importance = predictor.get_feature_importance(feature_names)

    # Save feature importance
    joblib.dump(feature_importance, 'models/feature_importance.pkl')

    print("\n" + "="*70)
    print("✓ MODEL TRAINING COMPLETE!")
    print("="*70)

    # Summary
    print("\nMODEL PERFORMANCE SUMMARY:")
    print("-"*70)
    results_df = pd.DataFrame({
        name: {
            'Accuracy': f"{res['accuracy']:.4f}",
            'Precision': f"{res['precision']:.4f}",
            'Recall': f"{res['recall']:.4f}",
            'F1-Score': f"{res['f1_score']:.4f}",
            'ROC-AUC': f"{res['roc_auc']:.4f}"
        }
        for name, res in results.items()
    }).T
    print(results_df)

    return predictor, results


if __name__ == "__main__":
    predictor, results = train_and_save_all_models()
