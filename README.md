# Credit Risk Prediction

Production-grade Streamlit web application for credit risk scoring using an XGBoost model trained on the Lending Club dataset. The app provides real-time single applicant scoring, batch scoring, explainability with SHAP, and a model insights dashboard.

## Features
- Real-time credit risk scoring (0–1000) with Low/Medium/High bands
- SHAP-based explainability for top risk drivers and waterfall plots
- Batch scoring with validation, summary stats, charts, and CSV export
- Model insights: ROC, confusion matrix, feature importance, score distribution
- Financial-terminal inspired UI with custom CSS and animations

## Project Structure
```
webapp/
  app.py
  pages/
    1_🏠_Home.py
    2_🔍_Single_Assessment.py
    3_📊_Batch_Assessment.py
    4_🧠_Model_Insights.py
  components/
    css.py
    charts.py
    gauge.py
    shap_plots.py
    sidebar.py
  utils/
    loader.py
    feature_pipeline.py
    predict.py
config/
  config.yaml
models/
  saved/
  scalers/
Data/
  processed/
```

## Requirements
- Python 3.10+
- See `requirements.txt`

## Quick Start
From the project root:
```
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
streamlit run webapp/app.py
```

Open `http://localhost:8501`.

## Data Notes
- Large training data files are excluded from Git (`Data/processed/X_train.csv`).
- Required artifacts for the app:
  - `models/saved/best_model.pkl`
  - `models/scalers/scaler.pkl`
  - `models/saved/shap_explainer.pkl`
  - `Data/processed/X_test_fe.csv`
  - `Data/processed/y_test.csv`
  - `Data/processed/feature_importance.csv`

## Configuration
Edit `config/config.yaml` to update UI metrics and model metadata (AUC, KS, Gini, last trained date, etc.).

## Usage
- Single Assessment: enter applicant details and click “Analyze Credit Risk”.
- Batch Assessment: upload a CSV using the template; download results and reports.
- Model Insights: review performance metrics and feature importance.

## License
Add a license if you plan to distribute this project.
