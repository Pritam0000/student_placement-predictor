"""
Data Visualization and EDA Module
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots


class DataVisualizer:
    """Generate visualizations for EDA and model results"""

    def __init__(self, df):
        self.df = df
        sns.set_style("whitegrid")
        plt.rcParams['figure.figsize'] = (10, 6)

    def plot_target_distribution(self):
        """Plot placement status distribution"""
        fig = px.pie(
            self.df,
            names='PlacementStatus',
            title='Placement Status Distribution',
            color_discrete_sequence=['#FF6B6B', '#4ECDC4'],
            hole=0.4
        )
        fig.update_traces(textposition='inside', textinfo='percent+label')
        return fig

    def plot_cgpa_distribution(self):
        """Plot CGPA distribution by placement status"""
        fig = px.box(
            self.df,
            x='PlacementStatus',
            y='CGPA',
            color='PlacementStatus',
            title='CGPA Distribution by Placement Status',
            color_discrete_sequence=['#FF6B6B', '#4ECDC4']
        )
        fig.update_layout(showlegend=False)
        return fig

    def plot_aptitude_distribution(self):
        """Plot Aptitude Test Score distribution"""
        fig = px.histogram(
            self.df,
            x='AptitudeTestScore',
            color='PlacementStatus',
            title='Aptitude Test Score Distribution',
            nbins=30,
            barmode='overlay',
            opacity=0.7,
            color_discrete_sequence=['#FF6B6B', '#4ECDC4']
        )
        return fig

    def plot_correlation_heatmap(self):
        """Plot correlation heatmap"""
        # Prepare numerical data
        df_encoded = self.df.copy()

        # Encode categorical variables
        for col in ['ExtracurricularActivities', 'PlacementTraining', 'PlacementStatus']:
            if col in df_encoded.columns:
                df_encoded[col] = df_encoded[col].map({'Yes': 1, 'No': 0, 'Placed': 1, 'NotPlaced': 0})

        # Select numerical columns
        numerical_cols = df_encoded.select_dtypes(include=[np.number]).columns
        corr_matrix = df_encoded[numerical_cols].corr()

        # Create plotly heatmap
        fig = go.Figure(data=go.Heatmap(
            z=corr_matrix.values,
            x=corr_matrix.columns,
            y=corr_matrix.columns,
            colorscale='RdBu',
            zmid=0,
            text=corr_matrix.values.round(2),
            texttemplate='%{text}',
            textfont={"size": 8},
            colorbar=dict(title="Correlation")
        ))

        fig.update_layout(
            title='Feature Correlation Heatmap',
            width=800,
            height=700
        )
        return fig

    def plot_feature_importance(self, importance_dict, model_name='Random Forest'):
        """Plot feature importance"""
        if model_name not in importance_dict:
            # Use first available model
            model_name = list(importance_dict.keys())[0]

        importance_df = pd.DataFrame({
            'Feature': list(importance_dict[model_name].keys()),
            'Importance': list(importance_dict[model_name].values())
        }).sort_values('Importance', ascending=True)

        fig = px.bar(
            importance_df,
            x='Importance',
            y='Feature',
            orientation='h',
            title=f'Feature Importance - {model_name}',
            color='Importance',
            color_continuous_scale='Viridis'
        )
        fig.update_layout(showlegend=False, height=500)
        return fig

    def plot_categorical_features(self):
        """Plot categorical features vs placement"""
        fig = make_subplots(
            rows=1, cols=2,
            subplot_titles=('Extracurricular Activities', 'Placement Training'),
            specs=[[{"type": "bar"}, {"type": "bar"}]]
        )

        # Extracurricular Activities
        extra_data = self.df.groupby(['ExtracurricularActivities', 'PlacementStatus']).size().unstack()
        fig.add_trace(
            go.Bar(name='NotPlaced', x=extra_data.index, y=extra_data.get('NotPlaced', [0, 0]),
                  marker_color='#FF6B6B'),
            row=1, col=1
        )
        fig.add_trace(
            go.Bar(name='Placed', x=extra_data.index, y=extra_data.get('Placed', [0, 0]),
                  marker_color='#4ECDC4'),
            row=1, col=1
        )

        # Placement Training
        training_data = self.df.groupby(['PlacementTraining', 'PlacementStatus']).size().unstack()
        fig.add_trace(
            go.Bar(name='NotPlaced', x=training_data.index, y=training_data.get('NotPlaced', [0, 0]),
                  marker_color='#FF6B6B', showlegend=False),
            row=1, col=2
        )
        fig.add_trace(
            go.Bar(name='Placed', x=training_data.index, y=training_data.get('Placed', [0, 0]),
                  marker_color='#4ECDC4', showlegend=False),
            row=1, col=2
        )

        fig.update_layout(
            title_text="Categorical Features Impact on Placement",
            barmode='group',
            height=400,
            showlegend=True
        )
        return fig

    def plot_experience_metrics(self):
        """Plot internships, projects, workshops"""
        fig = make_subplots(
            rows=1, cols=3,
            subplot_titles=('Internships', 'Projects', 'Workshops/Certifications')
        )

        colors = {'NotPlaced': '#FF6B6B', 'Placed': '#4ECDC4'}

        for status in ['NotPlaced', 'Placed']:
            status_data = self.df[self.df['PlacementStatus'] == status]

            # Internships
            fig.add_trace(
                go.Histogram(x=status_data['Internships'], name=status,
                           marker_color=colors[status], opacity=0.7,
                           showlegend=(True)),
                row=1, col=1
            )

            # Projects
            fig.add_trace(
                go.Histogram(x=status_data['Projects'], name=status,
                           marker_color=colors[status], opacity=0.7,
                           showlegend=False),
                row=1, col=2
            )

            # Workshops
            fig.add_trace(
                go.Histogram(x=status_data['Workshops/Certifications'], name=status,
                           marker_color=colors[status], opacity=0.7,
                           showlegend=False),
                row=1, col=3
            )

        fig.update_layout(
            title_text="Experience Metrics Distribution",
            barmode='overlay',
            height=400
        )
        return fig

    def plot_model_comparison(self, results):
        """Compare model performances"""
        metrics = ['accuracy', 'precision', 'recall', 'f1_score', 'roc_auc']
        model_names = list(results.keys())

        data = []
        for metric in metrics:
            values = [results[model][metric] for model in model_names]
            data.append(go.Bar(name=metric.replace('_', ' ').title(), x=model_names, y=values))

        fig = go.Figure(data=data)
        fig.update_layout(
            title='Model Performance Comparison',
            xaxis_title='Models',
            yaxis_title='Score',
            barmode='group',
            height=500,
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
        )
        return fig

    def plot_confusion_matrix(self, cm, model_name='Model'):
        """Plot confusion matrix"""
        labels = ['Not Placed', 'Placed']

        fig = go.Figure(data=go.Heatmap(
            z=cm,
            x=labels,
            y=labels,
            text=cm,
            texttemplate='%{text}',
            textfont={"size": 16},
            colorscale='Blues',
            showscale=True
        ))

        fig.update_layout(
            title=f'Confusion Matrix - {model_name}',
            xaxis_title='Predicted',
            yaxis_title='Actual',
            width=500,
            height=500
        )
        return fig

    def plot_academic_performance(self):
        """Plot academic performance metrics"""
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('CGPA', 'SSC Marks', 'HSC Marks', 'Soft Skills Rating')
        )

        metrics = [
            ('CGPA', 1, 1),
            ('SSC_Marks', 1, 2),
            ('HSC_Marks', 2, 1),
            ('SoftSkillsRating', 2, 2)
        ]

        for metric, row, col in metrics:
            for status in ['NotPlaced', 'Placed']:
                data = self.df[self.df['PlacementStatus'] == status][metric]
                color = '#FF6B6B' if status == 'NotPlaced' else '#4ECDC4'

                fig.add_trace(
                    go.Violin(y=data, name=status, line_color=color,
                            showlegend=(row == 1 and col == 1)),
                    row=row, col=col
                )

        fig.update_layout(
            title_text="Academic Performance Distribution by Placement Status",
            height=700,
            showlegend=True
        )
        return fig


def generate_eda_report(df):
    """Generate comprehensive EDA report"""
    report = {}

    # Basic statistics
    report['total_students'] = len(df)
    report['placed_students'] = (df['PlacementStatus'] == 'Placed').sum()
    report['placement_rate'] = report['placed_students'] / report['total_students'] * 100

    # CGPA statistics
    report['avg_cgpa_placed'] = df[df['PlacementStatus'] == 'Placed']['CGPA'].mean()
    report['avg_cgpa_not_placed'] = df[df['PlacementStatus'] == 'NotPlaced']['CGPA'].mean()

    # Aptitude statistics
    report['avg_aptitude_placed'] = df[df['PlacementStatus'] == 'Placed']['AptitudeTestScore'].mean()
    report['avg_aptitude_not_placed'] = df[df['PlacementStatus'] == 'NotPlaced']['AptitudeTestScore'].mean()

    # Categorical insights
    report['extracurricular_impact'] = (
        df[df['ExtracurricularActivities'] == 'Yes']['PlacementStatus'] == 'Placed'
    ).sum() / (df['ExtracurricularActivities'] == 'Yes').sum() * 100

    report['training_impact'] = (
        df[df['PlacementTraining'] == 'Yes']['PlacementStatus'] == 'Placed'
    ).sum() / (df['PlacementTraining'] == 'Yes').sum() * 100

    return report
