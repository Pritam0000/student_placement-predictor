"""
Student Placement Prediction System
BTech Final Year Project - Streamlit Web Application
"""

import streamlit as st
import pandas as pd
import numpy as np
import joblib
import os
from pathlib import Path

# Import custom modules
from data_preprocessing import DataPreprocessor, preprocess_single_input
from visualizations import DataVisualizer, generate_eda_report

# Page configuration
st.set_page_config(
    page_title="Student Placement Predictor",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        padding: 1rem;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .sub-header {
        font-size: 1.2rem;
        text-align: center;
        color: #555;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .prediction-box {
        padding: 2rem;
        border-radius: 1rem;
        text-align: center;
        font-size: 1.5rem;
        font-weight: bold;
        margin: 1rem 0;
    }
    .placed {
        background-color: #d4edda;
        color: #155724;
        border: 2px solid #c3e6cb;
    }
    .not-placed {
        background-color: #f8d7da;
        color: #721c24;
        border: 2px solid #f5c6cb;
    }
    </style>
""", unsafe_allow_html=True)


def check_models_exist():
    """Check if trained models exist"""
    models_dir = Path('models')
    if not models_dir.exists():
        return False
    required_files = ['best_model.pkl', 'preprocessor.pkl', 'model_metadata.pkl']
    return all((models_dir / file).exists() for file in required_files)


def load_models_and_data():
    """Load trained models and preprocessor"""
    try:
        best_model = joblib.load('models/best_model.pkl')
        preprocessor_data = joblib.load('models/preprocessor.pkl')
        metadata = joblib.load('models/model_metadata.pkl')
        return best_model, preprocessor_data, metadata
    except Exception as e:
        st.error(f"Error loading models: {e}")
        return None, None, None


def home_page():
    """Home page with project overview"""
    st.markdown('<h1 class="main-header">🎓 Student Placement Prediction System</h1>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">AI-Powered Career Placement Predictor for Students</p>', unsafe_allow_html=True)

    st.markdown("---")

    # Project Overview
    col1, col2 = st.columns([2, 1])

    with col1:
        st.markdown("### 📊 Project Overview")
        st.markdown("""
        This intelligent system predicts student placement outcomes using **Machine Learning** algorithms.
        Built as a **BTech Final Year Project**, it analyzes various academic and non-academic factors to
        determine placement probability.

        **Key Features:**
        - 🤖 Multiple ML algorithms (Logistic Regression, Random Forest, SVM, XGBoost, etc.)
        - 📈 Real-time prediction with confidence scores
        - 📊 Comprehensive data analysis and visualizations
        - 🎯 Model performance comparison
        - 📁 Batch prediction support (CSV upload)
        - ☁️ Cloud-deployed on Streamlit

        **Technology Stack:**
        - **Frontend:** Streamlit
        - **ML Libraries:** Scikit-learn, XGBoost
        - **Data Processing:** Pandas, NumPy
        - **Visualization:** Plotly, Seaborn
        - **Deployment:** Streamlit Cloud
        """)

    with col2:
        st.markdown("### 📈 Dataset Info")
        if os.path.exists('placementdata.csv'):
            df = pd.read_csv('placementdata.csv')
            st.metric("Total Students", f"{len(df):,}")
            placed = (df['PlacementStatus'] == 'Placed').sum()
            st.metric("Placed Students", f"{placed:,}")
            st.metric("Placement Rate", f"{placed/len(df)*100:.1f}%")
            st.metric("Features", len(df.columns) - 2)

    st.markdown("---")

    # Model Status
    st.markdown("### 🤖 Model Status")
    if check_models_exist():
        st.success("✅ Models are trained and ready for predictions!")
        metadata = joblib.load('models/model_metadata.pkl')
        st.info(f"**Best Model:** {metadata['best_model_name']}")

        # Show model performance
        results = metadata['results']
        best_result = results[metadata['best_model_name']]

        cols = st.columns(4)
        cols[0].metric("Accuracy", f"{best_result['accuracy']:.2%}")
        cols[1].metric("Precision", f"{best_result['precision']:.2%}")
        cols[2].metric("Recall", f"{best_result['recall']:.2%}")
        cols[3].metric("F1-Score", f"{best_result['f1_score']:.2%}")
    else:
        st.warning("⚠️ Models not found. Please run model training first.")
        if st.button("🚀 Train Models Now"):
            with st.spinner("Training models... This may take a few minutes."):
                from model_training import train_and_save_all_models
                train_and_save_all_models()
                st.success("✅ Models trained successfully!")
                st.rerun()


def prediction_page():
    """Single student prediction page"""
    st.markdown('<h1 class="main-header">🔮 Placement Prediction</h1>', unsafe_allow_html=True)

    if not check_models_exist():
        st.error("⚠️ Models not trained yet. Please go to Home page and train models first.")
        return

    best_model, preprocessor_data, metadata = load_models_and_data()

    if best_model is None:
        st.error("Failed to load models. Please retrain the models.")
        return

    st.markdown("### Enter Student Details")

    # Input form
    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("#### 📚 Academic Performance")
        cgpa = st.slider("CGPA", 6.5, 10.0, 7.5, 0.1)
        ssc_marks = st.slider("SSC Marks (%)", 50, 100, 70)
        hsc_marks = st.slider("HSC Marks (%)", 50, 100, 70)
        aptitude_score = st.slider("Aptitude Test Score", 60, 90, 75)

    with col2:
        st.markdown("#### 💼 Experience & Skills")
        internships = st.selectbox("Number of Internships", [0, 1, 2])
        projects = st.selectbox("Number of Projects", [0, 1, 2, 3])
        workshops = st.selectbox("Workshops/Certifications", [0, 1, 2, 3])
        soft_skills = st.slider("Soft Skills Rating", 1.0, 5.0, 4.0, 0.1)

    with col3:
        st.markdown("#### 🎯 Activities & Training")
        extracurricular = st.selectbox("Extracurricular Activities", ["Yes", "No"])
        placement_training = st.selectbox("Placement Training", ["Yes", "No"])

    st.markdown("---")

    # Prediction button
    if st.button("🎯 Predict Placement Status", type="primary", use_container_width=True):
        # Prepare input data
        input_data = {
            'CGPA': cgpa,
            'Internships': internships,
            'Projects': projects,
            'Workshops/Certifications': workshops,
            'AptitudeTestScore': aptitude_score,
            'SoftSkillsRating': soft_skills,
            'ExtracurricularActivities': extracurricular,
            'PlacementTraining': placement_training,
            'SSC_Marks': ssc_marks,
            'HSC_Marks': hsc_marks
        }

        # Preprocess input
        try:
            input_scaled = preprocess_single_input(input_data)

            # Make prediction
            prediction = best_model.predict(input_scaled)[0]
            probability = best_model.predict_proba(input_scaled)[0]

            # Get label
            label_encoder = preprocessor_data['label_encoders']['PlacementStatus']
            result = label_encoder.inverse_transform([prediction])[0]
            confidence = probability[prediction] * 100

            # Display result
            st.markdown("### 📊 Prediction Result")

            if result == "Placed":
                st.markdown(f'''
                <div class="prediction-box placed">
                    ✅ HIGH CHANCE OF PLACEMENT<br>
                    <span style="font-size: 1.2rem;">Confidence: {confidence:.1f}%</span>
                </div>
                ''', unsafe_allow_html=True)
                st.balloons()
            else:
                st.markdown(f'''
                <div class="prediction-box not-placed">
                    ⚠️ NEEDS IMPROVEMENT<br>
                    <span style="font-size: 1.2rem;">Confidence: {confidence:.1f}%</span>
                </div>
                ''', unsafe_allow_html=True)

            # Probability breakdown
            st.markdown("### 📈 Probability Breakdown")
            col1, col2 = st.columns(2)
            col1.metric("Placed Probability", f"{probability[1]:.1%}",
                       delta=f"{probability[1]-0.5:.1%}" if probability[1] > 0.5 else f"{probability[1]-0.5:.1%}")
            col2.metric("Not Placed Probability", f"{probability[0]:.1%}",
                       delta=f"{probability[0]-0.5:.1%}" if probability[0] > 0.5 else f"{probability[0]-0.5:.1%}")

            # Recommendations
            st.markdown("### 💡 Recommendations")
            if result == "NotPlaced":
                recommendations = []
                if cgpa < 7.5:
                    recommendations.append("📚 Focus on improving CGPA (target: 7.5+)")
                if internships < 2:
                    recommendations.append("💼 Gain more internship experience")
                if projects < 2:
                    recommendations.append("🔨 Work on more projects")
                if aptitude_score < 80:
                    recommendations.append("🧠 Practice aptitude tests (target: 80+)")
                if extracurricular == "No":
                    recommendations.append("🎯 Participate in extracurricular activities")
                if soft_skills < 4.0:
                    recommendations.append("🗣️ Improve soft skills (communication, teamwork)")

                for rec in recommendations:
                    st.warning(rec)
            else:
                st.success("🎉 Great profile! Keep up the excellent work and prepare well for interviews.")

        except Exception as e:
            st.error(f"Error making prediction: {e}")


def batch_prediction_page():
    """Batch prediction from CSV upload"""
    st.markdown('<h1 class="main-header">📁 Batch Prediction</h1>', unsafe_allow_html=True)

    if not check_models_exist():
        st.error("⚠️ Models not trained yet. Please go to Home page and train models first.")
        return

    st.markdown("""
    ### Upload a CSV file with student data for batch predictions

    **Required columns:**
    - CGPA
    - Internships
    - Projects
    - Workshops/Certifications
    - AptitudeTestScore
    - SoftSkillsRating
    - ExtracurricularActivities (Yes/No)
    - PlacementTraining (Yes/No)
    - SSC_Marks
    - HSC_Marks
    """)

    uploaded_file = st.file_uploader("Choose a CSV file", type=['csv'])

    if uploaded_file is not None:
        try:
            df_upload = pd.read_csv(uploaded_file)
            st.success(f"✅ File uploaded successfully! ({len(df_upload)} students)")

            st.markdown("### 📊 Preview of uploaded data")
            st.dataframe(df_upload.head(10), use_container_width=True)

            if st.button("🚀 Run Predictions", type="primary"):
                best_model, preprocessor_data, _ = load_models_and_data()

                predictions = []
                probabilities = []

                for idx, row in df_upload.iterrows():
                    input_data = row.to_dict()
                    input_scaled = preprocess_single_input(input_data)
                    pred = best_model.predict(input_scaled)[0]
                    prob = best_model.predict_proba(input_scaled)[0]

                    label_encoder = preprocessor_data['label_encoders']['PlacementStatus']
                    result = label_encoder.inverse_transform([pred])[0]

                    predictions.append(result)
                    probabilities.append(prob[pred])

                df_upload['Predicted_Status'] = predictions
                df_upload['Confidence'] = [f"{p:.1%}" for p in probabilities]

                st.markdown("### 🎯 Prediction Results")
                st.dataframe(df_upload, use_container_width=True)

                # Summary
                placed_count = (df_upload['Predicted_Status'] == 'Placed').sum()
                total = len(df_upload)

                col1, col2, col3 = st.columns(3)
                col1.metric("Total Students", total)
                col2.metric("Predicted Placed", placed_count)
                col3.metric("Predicted Placement Rate", f"{placed_count/total:.1%}")

                # Download results
                csv = df_upload.to_csv(index=False)
                st.download_button(
                    label="📥 Download Results as CSV",
                    data=csv,
                    file_name="placement_predictions.csv",
                    mime="text/csv",
                    type="primary"
                )

        except Exception as e:
            st.error(f"Error processing file: {e}")


def eda_page():
    """Exploratory Data Analysis page"""
    st.markdown('<h1 class="main-header">📊 Data Analysis & Insights</h1>', unsafe_allow_html=True)

    if not os.path.exists('placementdata.csv'):
        st.error("Dataset not found!")
        return

    df = pd.read_csv('placementdata.csv')
    visualizer = DataVisualizer(df)

    # Generate EDA report
    report = generate_eda_report(df)

    # Key metrics
    st.markdown("### 📈 Key Insights")
    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Students", f"{report['total_students']:,}")
    col2.metric("Placement Rate", f"{report['placement_rate']:.1f}%")
    col3.metric("Avg CGPA (Placed)", f"{report['avg_cgpa_placed']:.2f}")
    col4.metric("Avg CGPA (Not Placed)", f"{report['avg_cgpa_not_placed']:.2f}")

    st.markdown("---")

    # Visualizations
    tab1, tab2, tab3, tab4 = st.tabs(["📊 Overview", "🎓 Academic", "💼 Experience", "🔍 Correlations"])

    with tab1:
        col1, col2 = st.columns(2)
        with col1:
            st.plotly_chart(visualizer.plot_target_distribution(), use_container_width=True)
        with col2:
            st.plotly_chart(visualizer.plot_categorical_features(), use_container_width=True)

        st.plotly_chart(visualizer.plot_aptitude_distribution(), use_container_width=True)

    with tab2:
        st.plotly_chart(visualizer.plot_academic_performance(), use_container_width=True)
        st.plotly_chart(visualizer.plot_cgpa_distribution(), use_container_width=True)

    with tab3:
        st.plotly_chart(visualizer.plot_experience_metrics(), use_container_width=True)

        st.markdown("### 💡 Experience Impact Analysis")
        col1, col2 = st.columns(2)
        col1.metric("Placement Rate (With Extracurricular)", f"{report['extracurricular_impact']:.1f}%")
        col2.metric("Placement Rate (With Training)", f"{report['training_impact']:.1f}%")

    with tab4:
        st.plotly_chart(visualizer.plot_correlation_heatmap(), use_container_width=True)


def model_performance_page():
    """Model performance comparison page"""
    st.markdown('<h1 class="main-header">🤖 Model Performance</h1>', unsafe_allow_html=True)

    if not check_models_exist():
        st.error("⚠️ Models not trained yet. Please go to Home page and train models first.")
        return

    metadata = joblib.load('models/model_metadata.pkl')
    results = metadata['results']

    # Best model info
    st.success(f"🏆 **Best Model:** {metadata['best_model_name']}")

    # Model comparison
    st.markdown("### 📊 Model Comparison")

    # Create comparison dataframe
    comparison_df = pd.DataFrame({
        'Model': list(results.keys()),
        'Accuracy': [results[m]['accuracy'] for m in results.keys()],
        'Precision': [results[m]['precision'] for m in results.keys()],
        'Recall': [results[m]['recall'] for m in results.keys()],
        'F1-Score': [results[m]['f1_score'] for m in results.keys()],
        'ROC-AUC': [results[m]['roc_auc'] for m in results.keys()]
    }).round(4)

    st.dataframe(comparison_df, use_container_width=True)

    # Visualize comparison
    df_vis = pd.read_csv('placementdata.csv')
    visualizer = DataVisualizer(df_vis)
    st.plotly_chart(visualizer.plot_model_comparison(results), use_container_width=True)

    # Individual model details
    st.markdown("### 🔍 Detailed Model Analysis")
    selected_model = st.selectbox("Select Model", list(results.keys()))

    if selected_model:
        model_result = results[selected_model]

        # Metrics
        col1, col2, col3, col4, col5 = st.columns(5)
        col1.metric("Accuracy", f"{model_result['accuracy']:.2%}")
        col2.metric("Precision", f"{model_result['precision']:.2%}")
        col3.metric("Recall", f"{model_result['recall']:.2%}")
        col4.metric("F1-Score", f"{model_result['f1_score']:.2%}")
        col5.metric("ROC-AUC", f"{model_result['roc_auc']:.2%}")

        # Confusion Matrix
        st.markdown("#### Confusion Matrix")
        cm = np.array(model_result['confusion_matrix'])
        st.plotly_chart(visualizer.plot_confusion_matrix(cm, selected_model), use_container_width=True)

        # Feature Importance (if available)
        if os.path.exists('models/feature_importance.pkl'):
            feature_importance = joblib.load('models/feature_importance.pkl')
            if selected_model in feature_importance:
                st.markdown("#### Feature Importance")
                st.plotly_chart(visualizer.plot_feature_importance(feature_importance, selected_model),
                              use_container_width=True)


def about_page():
    """About the project page"""
    st.markdown('<h1 class="main-header">ℹ️ About This Project</h1>', unsafe_allow_html=True)

    st.markdown("""
    ## 🎓 BTech Final Year Project

    ### Student Placement Prediction System

    This project demonstrates the application of **Machine Learning** and **Data Science**
    techniques to solve a real-world problem in the education sector.

    ---

    ### 🎯 Objectives

    1. Predict student placement outcomes with high accuracy
    2. Identify key factors influencing placement success
    3. Provide actionable insights for students and institutions
    4. Deploy an accessible web-based prediction system

    ---

    ### 🔧 Technical Architecture

    **Data Pipeline:**
    - Data Collection & Cleaning
    - Feature Engineering
    - SMOTE for handling class imbalance
    - Feature Scaling & Normalization

    **Machine Learning Models:**
    - Logistic Regression
    - Random Forest Classifier
    - Support Vector Machine (SVM)
    - Gradient Boosting
    - XGBoost
    - Decision Tree
    - Naive Bayes

    **Web Application:**
    - Built with Streamlit framework
    - Interactive visualizations using Plotly
    - Real-time predictions
    - Batch processing capability

    ---

    ### 📊 Dataset Features

    The system analyzes **11 key features:**

    | Category | Features |
    |----------|----------|
    | **Academic** | CGPA, SSC Marks, HSC Marks, Aptitude Test Score |
    | **Experience** | Internships, Projects, Workshops/Certifications |
    | **Skills** | Soft Skills Rating |
    | **Activities** | Extracurricular Activities, Placement Training |

    ---

    ### 🚀 Deployment

    - **Platform:** Streamlit Cloud
    - **Hosting:** Free tier, accessible globally
    - **Updates:** Continuous deployment via GitHub

    ---

    ### 📚 Learning Outcomes

    - End-to-end ML project development
    - Data preprocessing and feature engineering
    - Model training, evaluation, and comparison
    - Web application development
    - Cloud deployment
    - Version control with Git

    ---

    ### 👨‍💻 Future Enhancements

    - Deep Learning models (Neural Networks)
    - Real-time data integration
    - Mobile application
    - API development for integration
    - Advanced feature engineering
    - Explainable AI (SHAP values)

    ---

    ### 📧 Contact & Support

    For queries or suggestions, please create an issue on the GitHub repository.

    **Technology Stack:** Python | Scikit-learn | XGBoost | Streamlit | Plotly | Pandas

    ---

    <div style="text-align: center; padding: 2rem;">
        <p style="color: #666;">Made with ❤️ for BTech Final Year Project</p>
    </div>
    """, unsafe_allow_html=True)


def main():
    """Main application"""

    # Sidebar navigation
    st.sidebar.title("🎓 Navigation")

    pages = {
        "🏠 Home": home_page,
        "🔮 Predict Placement": prediction_page,
        "📁 Batch Prediction": batch_prediction_page,
        "📊 Data Analysis": eda_page,
        "🤖 Model Performance": model_performance_page,
        "ℹ️ About": about_page
    }

    selection = st.sidebar.radio("Go to", list(pages.keys()))

    # Display selected page
    pages[selection]()

    # Sidebar info
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 📌 Quick Info")
    st.sidebar.info("""
    **Project:** Student Placement Predictor

    **Type:** BTech Final Year Project

    **ML Models:** 7 algorithms

    **Accuracy:** Up to 85%+

    **Deployment:** Streamlit Cloud
    """)

    # Footer
    st.sidebar.markdown("---")
    st.sidebar.markdown("""
    <div style="text-align: center;">
        <p style="font-size: 0.8rem; color: #666;">
        © 2024 Student Placement Predictor<br>
        BTech Final Year Project
        </p>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
