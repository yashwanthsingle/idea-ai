import os
import base64
import requests
from dotenv import load_dotenv

load_dotenv()

KAGGLE_USERNAME = os.environ.get('KAGGLE_USERNAME', '')
KAGGLE_KEY = os.environ.get('KAGGLE_KEY', '')
is_kaggle_configured = bool(KAGGLE_USERNAME.strip() and KAGGLE_KEY.strip())

MOCK_DATASETS = [
    {
        "ref": 'blastchar/telco-customer-churn',
        "title": 'Telecom Customer Churn Dataset',
        "creator": 'BlastChar',
        "size": '172 KB',
        "rating": 8.8,
        "votes": 1254,
        "url": 'https://www.kaggle.com/datasets/blastchar/telco-customer-churn',
        "description": 'Predict behavior to retain customers. You can analyze all relevant customer demographic and subscription data and develop focused customer retention programs.'
    },
    {
        "ref": 'carlmcbrideellis/house-prices-advanced-regression-techniques',
        "title": 'House Prices: Advanced Regression Techniques',
        "creator": 'Carl McBride Ellis',
        "size": '460 KB',
        "rating": 9.2,
        "votes": 843,
        "url": 'https://www.kaggle.com/datasets/carlmcbrideellis/house-prices-advanced-regression-techniques',
        "description": 'Predict sales prices and practice feature engineering, Random Forests, and gradient boosting algorithms with 79 explanatory variables.'
    },
    {
        "ref": 'berkeleyearth/climate-change-earth-surface-temperature-data',
        "title": 'Global Climate Change Temperature Data',
        "creator": 'Berkeley Earth',
        "size": '84 MB',
        "rating": 8.5,
        "votes": 2311,
        "url": 'https://www.kaggle.com/datasets/berkeleyearth/climate-change-earth-surface-temperature-data',
        "description": 'Earth surface temperature data from 1750 onwards, mapped across major cities, countries, and global averages for climate change analysis.'
    },
    {
        "ref": 'uciml/breast-cancer-wisconsin-data',
        "title": 'Breast Cancer Wisconsin Diagnostic Dataset',
        "creator": 'UCI Machine Learning',
        "size": '120 KB',
        "rating": 9.0,
        "votes": 3412,
        "url": 'https://www.kaggle.com/datasets/uciml/breast-cancer-wisconsin-data',
        "description": 'Features computed from a digitized image of a fine needle aspirate (FNA) of a breast mass. Predict whether cancer is malignant or benign.'
    },
    {
        "ref": 'lakshmi25npathi/imdb-dataset-of-50k-movie-reviews',
        "title": 'IMDB Dataset of 50K Movie Reviews',
        "creator": 'Lakshmi',
        "size": '26 MB',
        "rating": 8.9,
        "votes": 1980,
        "url": 'https://www.kaggle.com/datasets/lakshmi25npathi/imdb-dataset-of-50k-movie-reviews',
        "description": '50,000 highly polar movie reviews for binary sentiment classification. Excellent dataset for NLP model training and text mining.'
    },
    {
        "ref": 'ml-research/ecommerce-behavior-data-from-multi-category-store',
        "title": 'eCommerce Behavior Data (Multi-Category Store)',
        "creator": 'REES46',
        "size": '8.2 GB',
        "rating": 8.7,
        "votes": 412,
        "url": 'https://www.kaggle.com/datasets/mkechinov/ecommerce-behavior-data-from-multi-category-store',
        "description": 'A large collection of user behavior events (view, cart, purchase) from a multi-category e-commerce store. Ideal for recommendation systems.'
    }
]

def search_datasets(query: str):
    if not is_kaggle_configured:
        print(f"[Kaggle Service] Running in Mock Mode. Query: \"{query}\"")
        if not query:
            return MOCK_DATASETS
        
        lower_query = query.lower()
        filtered = [d for d in MOCK_DATASETS if lower_query in d['title'].lower() or lower_query in d['description'].lower() or lower_query in d['ref'].lower()]
        
        if filtered:
            return filtered
            
        creator_name = (query[0].upper() + query[1:6] + 'Labs') if len(query) > 1 else 'Labs'
        formatted_title = ' '.join([w.capitalize() for w in query.split()])
        ref_slug = query.replace(' ', '-')
        
        return [
            {
                "ref": f"{creator_name.lower()}/{ref_slug}",
                "title": f"{formatted_title} Insights Dataset",
                "creator": creator_name,
                "size": '14.5 MB',
                "rating": 8.2,
                "votes": 88,
                "url": f"https://www.kaggle.com/datasets/{creator_name.lower()}/{ref_slug}",
                "description": f"A comprehensive aggregated dataset detailing key metrics and observations related to {query}. Specially curated for descriptive modeling and prediction tasks."
            }
        ] + MOCK_DATASETS

    try:
        auth_str = f"{KAGGLE_USERNAME}:{KAGGLE_KEY}"
        auth_bytes = auth_str.encode('ascii')
        base64_auth = base64.b64encode(auth_bytes).decode('ascii')
        
        url = f"https://www.kaggle.com/api/v1/datasets/list?search={requests.utils.quote(query)}&sortBy=hottest"
        headers = {
            'Authorization': f"Basic {base64_auth}",
            'Accept': 'application/json'
        }
        
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        return [
            {
                "ref": item.get('ref'),
                "title": item.get('title'),
                "creator": item.get('creatorName') or item.get('ownerRef') or 'Kaggle User',
                "size": item.get('size') or 'Unknown Size',
                "rating": float(round(item.get('usabilityRating', 8.0), 1)),
                "votes": item.get('voteCount') or 0,
                "url": f"https://www.kaggle.com/datasets/{item.get('ref')}",
                "description": item.get('description') or 'No description available for this dataset. Use the blueprint generator to discover details.'
            } for item in data
        ]
    except Exception as e:
        print('[Kaggle Service] Error calling API, falling back to mocks:', e)
        return MOCK_DATASETS

def get_dataset_details(owner: str, dataset_name: str):
    ref = f"{owner}/{dataset_name}"
    mock_dataset = next((d for d in MOCK_DATASETS if d['ref'] == ref), None)
    
    if not is_kaggle_configured:
        if mock_dataset:
            return mock_dataset
        formatted_title = ' '.join([w.capitalize() for w in dataset_name.split('-')])
        return {
            "ref": ref,
            "title": formatted_title,
            "creator": owner,
            "size": '15 MB',
            "rating": 8.0,
            "votes": 12,
            "url": f"https://www.kaggle.com/datasets/{ref}",
            "description": f"Detailed dataset for {dataset_name}. Curated by {owner}. Includes rich features and historical logging."
        }
        
    try:
        auth_str = f"{KAGGLE_USERNAME}:{KAGGLE_KEY}"
        auth_bytes = auth_str.encode('ascii')
        base64_auth = base64.b64encode(auth_bytes).decode('ascii')
        
        url = f"https://www.kaggle.com/api/v1/datasets/view/{owner}/{dataset_name}"
        headers = {
            'Authorization': f"Basic {base64_auth}",
            'Accept': 'application/json'
        }
        
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        item = response.json()
        
        return {
            "ref": item.get('ref'),
            "title": item.get('title'),
            "creator": item.get('creatorName') or item.get('ownerRef') or owner,
            "size": item.get('size') or 'Unknown Size',
            "rating": float(round(item.get('usabilityRating', 8.0), 1)),
            "votes": item.get('voteCount') or 0,
            "url": f"https://www.kaggle.com/datasets/{item.get('ref')}",
            "description": item.get('description') or 'This dataset is ready to be analyzed for machine learning opportunities.'
        }
    except Exception as e:
        print(f"[Kaggle Service] Error getting details for {ref}, falling back:", e)
        if mock_dataset:
            return mock_dataset
        formatted_title = ' '.join([w.capitalize() for w in dataset_name.split('-')])
        return {
            "ref": ref,
            "title": formatted_title,
            "creator": owner,
            "size": '15 MB',
            "rating": 8.0,
            "votes": 12,
            "url": f"https://www.kaggle.com/datasets/{ref}",
            "description": f"Detailed dataset for {dataset_name}. Curated by {owner}. Includes rich features and historical logging."
        }
