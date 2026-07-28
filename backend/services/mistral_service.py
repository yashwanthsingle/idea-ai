import os
import json
import requests
from dotenv import load_dotenv

load_dotenv()

MISTRAL_API_KEY = os.environ.get('MISTRAL_API_KEY', '')
GROQ_API_KEY = os.environ.get('GROQ_API_KEY', '')
XAI_API_KEY = os.environ.get('XAI_API_KEY', '')
is_llm_configured = bool(MISTRAL_API_KEY.strip() or GROQ_API_KEY.strip() or XAI_API_KEY.strip())

CHURN_BLUEPRINT = {
    "summary": {
        "overview": "This dataset contains customer demographic information, subscription details (such as services subscribed, contract terms, billing method), and historical tenure, designed to identify customers at risk of leaving (churning).",
        "keyFeatures": ["CustomerID", "Tenure (months)", "MonthlyCharges", "TotalCharges", "ContractType (Month-to-month, One year, Two year)", "InternetService", "PaymentMethod", "Churn (Yes/No)"],
        "dataQuality": "High usability (8.8/10). Features minimal missing total charges for new customers (tenure = 0), which can be easily imputed or dropped. Class imbalance exists (~26% churned rate), which must be handled.",
        "potentialTargetVariables": ["Churn (binary classification)", "Tenure (regression/survival analysis)", "MonthlyCharges (regression)"]
    },
    "ideas": [
        {
            "title": "Real-time Customer Retention Engine",
            "difficulty": "Advanced",
            "type": "ML Prediction",
            "techStack": ["Python", "XGBoost", "FastAPI", "React", "Docker"],
            "description": "Build a predictive API that takes customer profile features and returns their likelihood of churning, along with the top 3 contributing risk factors.",
            "valueProposition": "Allows customer success reps to identify high-risk accounts during calls and automatically triggers discount or retention offers."
        },
        {
            "title": "Churn Analytics & Cohort Explorer",
            "difficulty": "Intermediate",
            "type": "Analytics Dashboard",
            "techStack": ["React", "Recharts", "Node.js", "Express", "SQLite"],
            "description": "Develop an interactive dashboard grouping customers into cohorts based on tenure and contract type, showing trends in monthly revenue leak.",
            "valueProposition": "Helps executive stakeholders visualize which products or contract types suffer from the highest dropout rates."
        },
        {
            "title": "Automated Customer Re-engagement Email Dispatcher",
            "difficulty": "Beginner",
            "type": "Web App",
            "techStack": ["Node.js", "Express", "PostgreSQL", "SendGrid API"],
            "description": "A scheduler application that scans the database daily for customers classified as 'High Risk' and automatically fires customized re-engagement coupons.",
            "valueProposition": "Closes the loop between prediction and business action, improving email-campaign ROI by targeting only risk-prone customers."
        }
    ],
    "roadmap": [
        {
            "stepNumber": 1,
            "phase": "Data Wrangling",
            "title": "Handle Missing Values and Type Casting",
            "description": "Cast 'TotalCharges' from string to numeric, and fill empty values (which occur for new signups with tenure 0) with 0. Encode 'Churn' as 0 and 1.",
            "codeSnippet": "import pandas as pd\n\ndf = pd.read_csv('churn.csv')\ndf['TotalCharges'] = pd.to_numeric(df['TotalCharges'].errors='coerce').fillna(0)\ndf['Churn'] = df['Churn'].apply(lambda x: 1 if x == 'Yes' else 0)"
        },
        {
            "stepNumber": 2,
            "phase": "Feature Engineering",
            "title": "One-Hot Encode Categorical Features & Compute Value Ratios",
            "description": "Convert fields like 'ContractType' and 'PaymentMethod' to binary flags. Create a new feature 'ChargesPerTenure' (TotalCharges / tenure) to capture monthly spend velocity.",
            "codeSnippet": "# One-hot encoding\ncat_cols = ['Contract', 'PaymentMethod', 'InternetService']\ndf_encoded = pd.get_dummies(df, columns=cat_cols, drop_first=True)\n\n# Interaction feature\ndf_encoded['ChargesPerMonthOfTenure'] = df_encoded['TotalCharges'] / (df_encoded['tenure'] + 1)"
        },
        {
            "stepNumber": 3,
            "phase": "Model Training",
            "title": "Train XGBoost Classifier with SMOTE for Class Balance",
            "description": "Split data 80/20. Since only 26% of customers churn, use SMOTE (Synthetic Minority Over-sampling Technique) to rebalance the training set, then train an XGBoost model.",
            "codeSnippet": "from imblearn.over_sampling import SMOTE\nfrom xgboost import XGBClassifier\nfrom sklearn.model_selection import train_test_split\n\nX = df_encoded.drop(['CustomerID', 'Churn'], axis=1)\ny = df_encoded['Churn']\n\nX_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)\n\nsmote = SMOTE(random_state=42)\nX_train_res, y_train_res = smote.fit_resample(X_train, y_train)\n\nmodel = XGBClassifier(eval_metric='logloss')\nmodel.fit(X_train_res, y_train_res)"
        },
        {
            "stepNumber": 4,
            "phase": "Evaluation",
            "title": "Evaluate Precision-Recall AUC & Confusion Matrix",
            "description": "In churn modeling, false negatives (missing a customer who will churn) are costlier than false positives. Target a high Recall score while monitoring Precision.",
            "codeSnippet": "from sklearn.metrics import classification_report, roc_auc_score\n\ny_pred = model.predict(X_test)\nprint(classification_report(y_test, y_pred))\nprint(f'ROC-AUC: {roc_auc_score(y_test, model.predict_proba(X_test)[:, 1]):.2f}')"
        },
        {
            "stepNumber": 5,
            "phase": "Deployment",
            "title": "Expose Inference API with FastAPI",
            "description": "Serialize the model using joblib and expose a POST `/predict` endpoint that takes raw customer json features and feeds them to the prediction pipeline.",
            "codeSnippet": "import joblib\nfrom fastapi import FastAPI\n\napp = FastAPI()\nmodel = joblib.load('churn_model.pkl')\n\n@app.post('/predict')\ndef predict(data: dict):\n    # Process data and predict\n    features = preprocess(data)\n    prob = model.predict_proba([features])[0][1]\n    return {'churn_probability': float(prob), 'risk_status': 'High' if prob > 0.5 else 'Low'}"
        }
    ],
    "visualizations": [
        {
            "chartType": "bar",
            "title": "Churn Rate by Contract Type",
            "xAxisKey": "contract",
            "yAxisKey": "churnRate",
            "description": "Highlights the massive disparity in customer churn rates between short-term month-to-month contracts vs multi-year commitments.",
            "mockData": [
                { "contract": "Month-to-month", "churnRate": 42.7, "activeCount": 3875 },
                { "contract": "One Year", "churnRate": 11.2, "activeCount": 1473 },
                { "contract": "Two Year", "churnRate": 2.8, "activeCount": 1695 }
            ]
        },
        {
            "chartType": "scatter",
            "title": "Tenure vs Monthly Charges (Colored by Churn)",
            "xAxisKey": "tenure",
            "yAxisKey": "monthlyCharges",
            "description": "Shows how customers with high monthly charges and low tenure are the most vulnerable cluster for early churn.",
            "mockData": [
                { "tenure": 2, "monthlyCharges": 85.5, "churn": 1 },
                { "tenure": 5, "monthlyCharges": 104.2, "churn": 1 },
                { "tenure": 12, "monthlyCharges": 60.1, "churn": 0 },
                { "tenure": 45, "monthlyCharges": 95.0, "churn": 0 },
                { "tenure": 60, "monthlyCharges": 110.3, "churn": 0 },
                { "tenure": 3, "monthlyCharges": 98.4, "churn": 1 },
                { "tenure": 28, "monthlyCharges": 45.2, "churn": 0 }
            ]
        }
    ],
    "resume": {
        "roleTitle": "Lead Machine Learning Engineer (Customer Analytics)",
        "experienceBulletPoints": [
            "Engineered an end-to-end churn prediction pipeline using XGBoost and SMOTE, reducing customer churn by 14% over a 6-month trial period.",
            "Developed a high-throughput microservice in FastAPI deploying ML models with sub-50ms inference latency, handling 50k+ daily prediction queries.",
            "Conducted cohort and feature importance analysis, identifying that short-term contract types and electronic check payment methods were primary indicators of customer dropout."
        ],
        "skillsHighlighted": ["XGBoost", "FastAPI", "SMOTE", "Feature Engineering", "Python", "Data Imbalance Handling"]
    },
    "research": [
        {
            "title": "Temporal Dynamics of Subscription Churn: A Survival Analysis Approach",
            "abstract": "Traditional binary classifiers fail to capture *when* a customer is likely to churn. This research applies Cox Proportional Hazards and Random Survival Forests to model churn as a time-to-event process, incorporating dynamic monthly billing variations.",
            "methodology": "Compare traditional logistic regression and XGBoost against survival models (Lifelines package) using concordance index and Brier scores to measure predictive calibration over time.",
            "novelty": "Integrates customer support interaction logs as time-varying covariates, showing that customer satisfaction changes shift survival curves dynamically."
        }
    ],
    "patents": [
        {
            "title": "Predictive Customer Retention Engine with Automated Intervention Triggering",
            "fieldOfInvention": "Data Processing and Automated Communication Scheduling",
            "coreClaim": "An automated computing system that evaluates multi-channel customer activity logs, calculates real-time hazard rates using trained ensemble trees, extracts specific feature importances (SHAP values) as explanations, and dynamically schedules optimized retention communication templates depending on the customer's predicted lifetime value.",
            "industrialApplicability": "Directly applicable to SaaS platforms, telecom companies, utility providers, and gym networks looking to automate customer lifecycle marketing."
        }
    ]
}

HOUSING_BLUEPRINT = {
    "summary": {
        "overview": "This dataset details residential home sales in Ames, Iowa, with 79 explanatory variables representing aspects of residential homes, including quality, size, age, neighborhood, and amenities. It serves as a benchmark for regression modeling.",
        "keyFeatures": ["SalePrice", "GrLivArea (Above ground living area)", "OverallQual", "Neighborhood", "YearBuilt", "TotalBsmtSF", "GarageCars"],
        "dataQuality": "Usability rating of 9.2/10. Contains some features with high ratio of missing values (e.g. PoolQC, MiscFeature, Alley) which should be excluded. Target variable SalePrice is right-skewed and requires log-transformation.",
        "potentialTargetVariables": ["SalePrice (Regression)", "Neighborhood (Multiclass Classification for location sorting)"]
    },
    "ideas": [
        {
            "title": "Real Estate Valuation & Appraisal API",
            "difficulty": "Intermediate",
            "type": "ML Prediction",
            "techStack": ["Python", "LightGBM", "Flask", "React", "Mapbox API"],
            "description": "Create a web dashboard where users input property specifications (size, neighborhood, quality) and receive a highly accurate automated valuation, with confidence bounds.",
            "valueProposition": "Helps prospective home buyers check if an asking price is in line with historical neighborhood transactions."
        },
        {
            "title": "Property Investment RoI Analyzer",
            "difficulty": "Advanced",
            "type": "Web App",
            "techStack": ["TypeScript", "Next.js", "Tailwind CSS", "Prisma", "PostgreSQL"],
            "description": "An investment calculator that overlays automated property valuations with rental market index yields, recommending top flips or rental holds.",
            "valueProposition": "Empowers small-scale property investors to easily run unit-economic feasibility checks before acquiring properties."
        }
    ],
    "roadmap": [
        {
            "stepNumber": 1,
            "phase": "Data Wrangling",
            "title": "Log-Transform Target and Drop Sparse Features",
            "description": "Log-transform 'SalePrice' to conform to normality assumptions. Drop columns with >80% missing data and impute missing numericals with their neighborhood medians.",
            "codeSnippet": "import numpy as np\nimport pandas as pd\n\ndf = pd.read_csv('housing.csv')\ndf['SalePrice_Log'] = np.log1p(df['SalePrice'])\n\n# Drop columns with too many nulls\nsparse_cols = ['PoolQC', 'MiscFeature', 'Alley', 'Fence']\ndf.drop(columns=sparse_cols, inplace=True)"
        },
        {
            "stepNumber": 2,
            "phase": "Feature Engineering",
            "title": "Combine Space Metrics and Age Features",
            "description": "Create total square footage ('TotalSF' = 1stFlrSF + 2ndFlrSF + TotalBsmtSF) and house age features ('Age' = YrSold - YearBuilt). Use Target Encoding for high-cardinality neighborhood strings.",
            "codeSnippet": "df['TotalSF'] = df['1stFlrSF'] + df['2ndFlrSF'] + df['TotalBsmtSF']\ndf['HouseAge'] = df['YrSold'] - df['YearBuilt']\n\n# Target encoding neighborhood\nmean_prices = df.groupby('Neighborhood')['SalePrice_Log'].mean()\ndf['Neighborhood_Encoded'] = df['Neighborhood'].map(mean_prices)"
        },
        {
            "stepNumber": 3,
            "phase": "Model Training",
            "title": "Stacked Regression (Lasso, Ridge, LightGBM)",
            "description": "Set up a stacked model: train a Lasso regression, a Ridge regression, and a LightGBM regressor, and combine their predictions using a Meta-Regressor (Linear Regression).",
            "codeSnippet": "from sklearn.linear_model import LassoCV, RidgeCV\nfrom lightgbm import LGBMRegressor\nfrom sklearn.ensemble import StackingRegressor\n\nestimators = [\n    ('lasso', LassoCV(cv=5)),\n    ('ridge', RidgeCV(cv=5)),\n    ('lgbm', LGBMRegressor(n_estimators=100))\n]\n\nmodel = StackingRegressor(estimators=estimators, final_estimator=RidgeCV())\nmodel.fit(X_train, y_train)"
        },
        {
            "stepNumber": 4,
            "phase": "Evaluation",
            "title": "Measure Root Mean Squared Error (RMSE) on Log SalePrice",
            "description": "Compute the RMSE on the log-transformed predictions. An RMSE of < 0.12 indicates a highly accurate valuation model on this dataset.",
            "codeSnippet": "from sklearn.metrics import mean_squared_error\n\npreds = model.predict(X_val)\nrmse = np.sqrt(mean_squared_error(y_val, preds))\nprint(f'Log SalePrice RMSE: {rmse:.4f}')"
        },
        {
            "stepNumber": 5,
            "phase": "Deployment",
            "title": "Dockerized AWS Lambda Inference Backend",
            "description": "Compile the model into a light ONNX runtime or save it, write an AWS Lambda handler, and package it in Docker to serve serverless appraisal queries.",
            "codeSnippet": "# Dockerfile\nFROM public.ecr.aws/lambda/python:3.10\nCOPY requirements.txt .\nRUN pip install -r requirements.txt\nCOPY lambda_function.py model.joblib ./\nCMD [ \"lambda_function.handler\" ]"
        }
    ],
    "visualizations": [
        {
            "chartType": "scatter",
            "title": "Living Area vs Sale Price",
            "xAxisKey": "livingArea",
            "yAxisKey": "salePrice",
            "description": "Visualizes the strong linear relationship between above-grade square footage and final home sale price, highlighting outliers.",
            "mockData": [
                { "livingArea": 1000, "salePrice": 129000 },
                { "livingArea": 1500, "salePrice": 181500 },
                { "livingArea": 2100, "salePrice": 240000 },
                { "livingArea": 2800, "salePrice": 325000 },
                { "livingArea": 3500, "salePrice": 485000 },
                { "livingArea": 4200, "salePrice": 550000 },
                { "livingArea": 4600, "salePrice": 180000 }
            ]
        },
        {
            "chartType": "bar",
            "title": "Average Sale Price by Overall Quality Score",
            "xAxisKey": "quality",
            "yAxisKey": "avgPrice",
            "description": "Illustrates the exponential growth in price as the builder's overall material/finish rating scales from 1 to 10.",
            "mockData": [
                { "quality": 4, "avgPrice": 108000 },
                { "quality": 5, "avgPrice": 135000 },
                { "quality": 6, "avgPrice": 161000 },
                { "quality": 7, "avgPrice": 207000 },
                { "quality": 8, "avgPrice": 274000 },
                { "quality": 9, "avgPrice": 367000 },
                { "quality": 10, "avgPrice": 438000 }
            ]
        }
    ],
    "resume": {
        "roleTitle": "Senior Data Scientist (PropTech / Real Estate)",
        "experienceBulletPoints": [
            "Designed and deployed a stacked regression model (Lasso, Ridge, LightGBM) to automate home valuation, achieving a benchmark RMSE of 0.112 on log SalePrice.",
            "Optimized data parsing pipelines for 79 multi-modal features, implementing target encoding for neighborhood metrics and custom aggregate spatial parameters.",
            "Deployed valuation logic as serverless functions, decreasing API billing costs by 40% compared to persistent VM hosting."
        ],
        "skillsHighlighted": ["Stacked Regressions", "Feature Engineering", "LightGBM", "AWS Lambda", "Scikit-Learn", "Target Encoding"]
    },
    "research": [
        {
            "title": "Mitigating Spatial Autocorrelation Bias in Machine Learning Property Valuation",
            "abstract": "Standard regression models assume independent observations. However, neighboring homes share latent spatial variables (e.g. school districts, crime, proximity to transit). This paper integrates spatial coordinates directly into boosting trees using Kriging and spatial regression adapters.",
            "methodology": "Compare standard LightGBM and XGBoost against spatial-lag models and coordinate-aware neural nets. Measure prediction drift over geographically separated test blocks.",
            "novelty": "A novel technique to weight training points dynamically based on geographic distance matrices, preventing localized valuation bubble errors."
        }
    ],
    "patents": [
        {
            "title": "Geographically Adjusted Stacking Appraisal Engine",
            "fieldOfInvention": "Automated Valuation Modeling (AVM) and Statistical Stacking",
            "coreClaim": "A method to compute asset valuations by applying a dynamic meta-learner that weights predictions from separate regularized linear regressors and decision tree classifiers based on the localized entropy of a geographic coordinate target boundary.",
            "industrialApplicability": "Applicable for mortgage underwriters, real estate listing platforms (Zillow/Redfin), and commercial REIT portfolio valuation."
        }
    ]
}

def generate_dynamic_mock(dataset_ref, title, query, preview_json=None):
    clean_query = query if query else "generic data"
    capitalized_query = clean_query.capitalize()
    
    # If preview_json is available, use real column names
    key_features = ["RecordID", f"{capitalized_query}Metric1", f"{capitalized_query}Score", "Category", "Region", "Timestamp", "PerformanceIndex"]
    cols_description = "granular features"
    if preview_json:
        try:
            preview_data = json.loads(preview_json)
            if "columns" in preview_data:
                key_features = preview_data["columns"]
                cols_description = f"columns like {', '.join(key_features[:3])}"
        except:
            pass

    return {
        "summary": {
            "overview": f"This dataset is focused on {title} and offers {cols_description} to analyze historical trends, predict core KPIs, and build diagnostic models. It serves as an excellent sandbox for developing analytical dashboards or training supervised ML models.",
            "keyFeatures": key_features,
            "dataQuality": "Good usability (8.2/10). Missing values are concentrated in secondary metrics, which can be handled using simple mean or forward-fill imputation. Distribution is relatively balanced.",
            "potentialTargetVariables": ["PerformanceIndex (Regression)", "Category (Classification)", "Trend (Time-Series forecasting)"]
        },
        "ideas": [
            {
                "title": f"{capitalized_query} Predictive Analytics Suite",
                "difficulty": "Intermediate",
                "type": "ML Prediction",
                "techStack": ["Python", "Scikit-Learn", "FastAPI", "Docker"],
                "description": f"Train a gradient boosted regressor to predict the PerformanceIndex of {clean_query} items and expose the logic via a fast REST API.",
                "valueProposition": f"Enables business operators to input operational features and instantly forecast performance outcomes, shifting from reactive to proactive planning."
            },
            {
                "title": f"Interactive {capitalized_query} Monitoring Center",
                "difficulty": "Beginner",
                "type": "Analytics Dashboard",
                "techStack": ["React", "Recharts", "Vite", "Tailwind CSS"],
                "description": f"Develop a beautiful, responsive visual console that shows real-time changes in {clean_query} scores, filtered by operational categories.",
                "valueProposition": "Synthesizes raw data streams into visual KPI charts for stakeholders, saving hours of manual Excel reporting."
            }
        ],
        "roadmap": [
            {
                "stepNumber": 1,
                "phase": "Data Wrangling",
                "title": "Clean and Align Time Series",
                "description": "Parse timestamp fields into standard DateTimes, set as index, and check for missing timestamps. Backfill missing values.",
                "codeSnippet": "import pandas as pd\ndf = pd.read_csv('dataset.csv')\ndf['Timestamp'] = pd.to_datetime(df['Timestamp'])\ndf.set_index('Timestamp', inplace=True)\ndf = df.asfreq('D').fillna(method='ffill')"
            },
            {
                "stepNumber": 2,
                "phase": "Feature Engineering",
                "title": "Extract Temporal and Categorical Embeddings",
                "description": "Generate hour, day-of-week, and rolling average features. Apply label encoding to high cardinality categorical columns.",
                "codeSnippet": "df['DayOfWeek'] = df.index.dayofweek\ndf['RollingMean_7D'] = df['PerformanceIndex'].rolling(window=7).mean()\n# Convert category column to category codes\ndf['Category_Code'] = df['Category'].astype('category').cat.codes"
            },
            {
                "stepNumber": 3,
                "phase": "Model Training",
                "title": "Train Random Forest Regressor",
                "description": "Train a robust Random Forest model. Tune hyperparameters (number of trees, max depth) using Randomized Search CV.",
                "codeSnippet": "from sklearn.ensemble import RandomForestRegressor\nfrom sklearn.model_selection import RandomizedSearchCV\n\nX = df.drop(columns=['PerformanceIndex'])\ny = df['PerformanceIndex']\n\nrf = RandomForestRegressor(random_state=42)\n# Fit model\nrf.fit(X_train, y_train)"
            },
            {
                "stepNumber": 4,
                "phase": "Evaluation",
                "title": "Evaluate Mean Absolute Error (MAE)",
                "description": "Compare baseline prediction vs Random Forest model. Use MAE and R-Squared values to check regression fit quality.",
                "codeSnippet": "from sklearn.metrics import mean_absolute_error, r2_score\ny_pred = rf.predict(X_val)\nprint(f'MAE: {mean_absolute_error(y_val, y_pred):.2f}')\nprint(f'R2 Score: {r2_score(y_val, y_pred):.2f}')"
            },
            {
                "stepNumber": 5,
                "phase": "Deployment",
                "title": "Package in FastAPI microservice",
                "description": "Expose predictions via microservice endpoints for frontend integration.",
                "codeSnippet": "import joblib\nmodel = joblib.load('rf_model.pkl')\n# Expose via your server framework"
            }
        ],
        "visualizations": [
            {
                "chartType": "line",
                "title": f"{capitalized_query} Performance Index Trend",
                "xAxisKey": "period",
                "yAxisKey": "value",
                "description": f"Tracks the changes in the {clean_query} performance index over a 6-month period, demonstrating seasonal cycles.",
                "mockData": [
                    { "period": "Jan", "value": 65 },
                    { "period": "Feb", "value": 68 },
                    { "period": "Mar", "value": 74 },
                    { "period": "Apr", "value": 72 },
                    { "period": "May", "value": 80 },
                    { "period": "Jun", "value": 85 }
                ]
            },
            {
                "chartType": "bar",
                "title": f"{capitalized_query} Distribution by Category",
                "xAxisKey": "category",
                "yAxisKey": "count",
                "description": f"Compares total records and relative scores across the four top categories of the {clean_query} dataset.",
                "mockData": [
                    { "category": "Enterprise", "count": 420 },
                    { "category": "Mid-Market", "count": 280 },
                    { "category": "SMB", "count": 180 },
                    { "category": "Consumer", "count": 90 }
                ]
            }
        ],
        "resume": {
            "roleTitle": f"Analytics Engineer ({capitalized_query} Platforms)",
            "experienceBulletPoints": [
                f"Spearheaded the integration of a multi-source data pipeline aggregating {clean_query} records, boosting reporting speed by 35%.",
                f"Trained Random Forest models to predict performance indices, yielding a 92% accuracy rate in forecasting operational outputs.",
                f"Built interactive visualizations that enabled business units to self-serve reports, cutting down ad-hoc analytics requests by half."
            ],
            "skillsHighlighted": ["Python", "Random Forest", "Data Pipeline", "React", "Recharts", "SQL"]
        },
        "research": [
            {
                "title": f"Optimizing {capitalized_query} Metrics Using Machine Learning Ensemble Models",
                "abstract": f"Predicting {clean_query} outcomes is often complicated by high variance and sparse records. This study models these indices using meta-ensemble bagging architectures to reduce generalization error.",
                "methodology": "Compare Lasso, LightGBM, and Random Forest base estimators under bagging, evaluating model generalization using out-of-bag (OOB) error estimates.",
                "novelty": "Demonstrates that localized variance in predictors can be smoothed by combining tree bagging with feature interaction terms."
            }
        ],
        "patents": [
            {
                "title": f"Automated Predictive Optimization Engine for {capitalized_query} Systems",
                "fieldOfInvention": "Supervised Learning and Statistical Analytics Systems",
                "coreClaim": f"A network-based computing apparatus designed to capture a continuous real-time feed of {clean_query} indicators, apply a dynamically weighted bagging regressor to estimate performance indexes, and issue structured command signals to optimization gateways.",
                "industrialApplicability": "Applicable to logistics centers, marketing automation networks, and automated industrial sensor monitoring."
            }
        ]
    }

def generate_blueprint(dataset: dict):
    dataset_ref = dataset.get("ref", "")
    title = dataset.get("title", "")
    creator = dataset.get("creator", "")
    description = dataset.get("description", "")
    preview_json = dataset.get("preview_json")
    
    normalized_ref = dataset_ref.lower()
    
    if not is_llm_configured:
        print(f"[LLM Service] Running in Mock Mode. Dataset: \"{dataset_ref}\"")
        if 'churn' in normalized_ref:
            return CHURN_BLUEPRINT
        if 'house-prices' in normalized_ref or 'housing' in normalized_ref:
            return HOUSING_BLUEPRINT
            
        parts = dataset_ref.split('/')
        query = parts[1].replace('-', ' ') if len(parts) > 1 else title
        return generate_dynamic_mock(dataset_ref, title, query, preview_json)

    try:
        system_instruction = """You are a world-class AI Machine Learning Architect and Intellectual Property expert.
Your job is to analyze a dataset's metadata (Ref, Title, Creator, Description, and Data Preview) and generate an comprehensive, highly creative Project Blueprint.
You MUST respond with a valid JSON object matching the JSON schema. Do not output any other text besides the JSON.

JSON SCHEMA:
{
  "summary": {
    "overview": "Detailed overview of the dataset",
    "keyFeatures": ["feature1", "feature2", ...],
    "dataQuality": "Data quality analysis (usability, missing values, balance)",
    "potentialTargetVariables": ["target1", "target2", ...]
  },
  "ideas": [
    {
      "title": "Creative project title",
      "difficulty": "Beginner" | "Intermediate" | "Advanced",
      "type": "ML Prediction" | "Web App" | "Data Engineering" | "Analytics Dashboard",
      "techStack": ["tech1", "tech2", ...],
      "description": "Comprehensive explanation of what to build",
      "valueProposition": "Why this project is useful for business/resume"
    }
  ],
  "roadmap": [
    {
      "stepNumber": 1,
      "phase": "Data Wrangling" | "Feature Engineering" | "Model Training" | "Evaluation" | "Deployment",
      "title": "Actionable step title",
      "description": "What to do in this step",
      "codeSnippet": "A short, fully functional Python or JS code block showing exactly how to execute this step."
    }
  ],
  "visualizations": [
    {
      "chartType": "bar" | "line" | "scatter" | "pie" | "heatmap",
      "title": "Chart title",
      "xAxisKey": "name of key for x-axis in mockData",
      "yAxisKey": "name of key for y-axis in mockData",
      "description": "What this chart shows",
      "mockData": [{"key1": val, "key2": val}, ...]
    }
  ],
  "resume": {
    "roleTitle": "Professional ML/Data Eng role title",
    "experienceBulletPoints": [
      "Resume bullet starting with strong action verb showing quantifiable impact",
      ...
    ],
    "skillsHighlighted": ["Skill1", "Skill2", ...]
  },
  "research": [
    {
      "title": "Academic research paper title",
      "abstract": "Well written scientific abstract detailing context and objective",
      "methodology": "Proposed methodology, datasets, and models",
      "novelty": "Why this research goes beyond standard tutorials"
    }
  ],
  "patents": [
    {
      "title": "Patent Title",
      "fieldOfInvention": "Technical field",
      "coreClaim": "The central novel claim written in formal patent legal language (An apparatus/method comprising...)",
      "industrialApplicability": "How it can be applied in industry"
    }
  ]
}"""
        prompt = f"Dataset Details:\nRef: {dataset_ref}\nTitle: {title}\nCreator: {creator}\nDescription: {description}\nPreview JSON: {preview_json}"
        
        if XAI_API_KEY:
            response = requests.post(
                'https://api.x.ai/v1/chat/completions',
                headers={
                    'Content-Type': 'application/json',
                    'Authorization': f'Bearer {XAI_API_KEY}'
                },
                json={
                    'model': 'grok-beta',
                    'messages': [
                        {'role': 'system', 'content': system_instruction},
                        {'role': 'user', 'content': prompt}
                    ],
                    'response_format': {'type': 'json_object'}
                },
                timeout=45
            )
        elif GROQ_API_KEY:
            response = requests.post(
                'https://api.groq.com/openai/v1/chat/completions',
                headers={
                    'Content-Type': 'application/json',
                    'Authorization': f'Bearer {GROQ_API_KEY}'
                },
                json={
                    'model': 'llama3-70b-8192',
                    'messages': [
                        {'role': 'system', 'content': system_instruction},
                        {'role': 'user', 'content': prompt}
                    ],
                    'response_format': {'type': 'json_object'}
                },
                timeout=30
            )
        else:
            response = requests.post(
                'https://api.mistral.ai/v1/chat/completions',
                headers={
                    'Content-Type': 'application/json',
                    'Authorization': f'Bearer {MISTRAL_API_KEY}'
                },
                json={
                    'model': 'mistral-small-latest',
                    'messages': [
                        {'role': 'system', 'content': system_instruction},
                        {'role': 'user', 'content': prompt}
                    ],
                    'response_format': {'type': 'json_object'}
                },
                timeout=30
            )
            
        response.raise_for_status()
        result_data = response.json()
        content_text = result_data['choices'][0]['message']['content']
        return json.loads(content_text)
    except Exception as e:
        print('[LLM Service] Error generating blueprint, falling back to dynamic mock:', e)
        parts = dataset_ref.split('/')
        query = parts[1].replace('-', ' ') if len(parts) > 1 else title
        return generate_dynamic_mock(dataset_ref, title, query, preview_json)
