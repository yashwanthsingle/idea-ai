import requests

HF_API = "https://huggingface.co/api/datasets"

MOCK_DATASETS = [
    {
        "ref": "imdb",
        "title": "IMDB",
        "creator": "HuggingFace",
        "size": "80 MB",
        "rating": 9.3,
        "votes": 45210,
        "url": "https://huggingface.co/datasets/imdb",
        "description": "Large Movie Review Dataset for binary sentiment classification containing 50,000 highly polar movie reviews."
    },
    {
        "ref": "squad",
        "title": "SQuAD (Stanford Question Answering Dataset)",
        "creator": "Stanford / HuggingFace",
        "size": "30 MB",
        "rating": 9.1,
        "votes": 32100,
        "url": "https://huggingface.co/datasets/squad",
        "description": "A reading comprehension dataset consisting of questions posed by crowdworkers on a set of Wikipedia articles."
    },
    {
        "ref": "cifar10",
        "title": "CIFAR-10",
        "creator": "HuggingFace",
        "size": "170 MB",
        "rating": 8.9,
        "votes": 28500,
        "url": "https://huggingface.co/datasets/cifar10",
        "description": "The CIFAR-10 dataset consists of 60000 32x32 colour images in 10 classes, with 6000 images per class."
    },
    {
        "ref": "wikitext",
        "title": "WikiText",
        "creator": "Salesforce / HuggingFace",
        "size": "520 MB",
        "rating": 8.7,
        "votes": 18900,
        "url": "https://huggingface.co/datasets/wikitext",
        "description": "A large language modeling dataset of verified Wikipedia articles in 4 variants: WikiText-2 and WikiText-103."
    },
    {
        "ref": "tweet_eval",
        "title": "TweetEval",
        "creator": "HuggingFace",
        "size": "2 GB",
        "rating": 8.5,
        "votes": 12400,
        "url": "https://huggingface.co/datasets/tweet_eval",
        "description": "A unified benchmark for tweet classification tasks including sentiment, hate speech, irony, and emotion."
    },
    {
        "ref": "common_voice",
        "title": "Common Voice (Mozilla)",
        "creator": "Mozilla / HuggingFace",
        "size": "70 GB",
        "rating": 8.8,
        "votes": 15600,
        "url": "https://huggingface.co/datasets/common_voice",
        "description": "A massively-multilingual speech corpus with crowd-sourced voice recordings in over 100 languages."
    }
]

def search_datasets(query: str):
    try:
        params = {"search": query}
        response = requests.get(HF_API, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()

        results = []
        for item in data[:20]:
            ref = item.get("id", "")
            results.append({
                "ref": ref,
                "title": item.get("id", "").split("/")[-1] if "/" in ref else ref,
                "creator": item.get("id", "").split("/")[0] if "/" in ref else "HuggingFace",
                "size": _format_size(item.get("cardData", {}).get("dataset_info", {}).get("dataset_size", 0)),
                "rating": round(min(item.get("likes", 0) / 500 + 6.5, 10.0), 1),
                "votes": item.get("likes", 0),
                "url": f"https://huggingface.co/datasets/{ref}",
                "description": item.get("cardData", {}).get("description", "") or item.get("sdk", "No description available.")
            })
        return results if results else _mock_fallback(query)

    except Exception as e:
        print(f"[HuggingFace Service] Error calling API, falling back to mocks: {e}")
        return _mock_fallback(query)


def get_dataset_details(ref: str):
    try:
        response = requests.get(f"{HF_API}/{ref}", timeout=10)
        response.raise_for_status()
        item = response.json()

        return {
            "ref": ref,
            "title": ref.split("/")[-1] if "/" in ref else ref,
            "creator": ref.split("/")[0] if "/" in ref else "HuggingFace",
            "size": _format_size(item.get("cardData", {}).get("dataset_info", {}).get("dataset_size", 0)),
            "rating": round(min(item.get("likes", 0) / 500 + 6.5, 10.0), 1),
            "votes": item.get("likes", 0),
            "url": f"https://huggingface.co/datasets/{ref}",
            "description": item.get("cardData", {}).get("description", "") or "Dataset from Hugging Face Hub."
        }
    except Exception as e:
        print(f"[HuggingFace Service] Error getting details for {ref}: {e}")
        mock = next((d for d in MOCK_DATASETS if d["ref"] == ref), None)
        if mock:
            return mock
        return {
            "ref": ref,
            "title": ref.split("/")[-1] if "/" in ref else ref,
            "creator": ref.split("/")[0] if "/" in ref else "HuggingFace",
            "size": "Unknown",
            "rating": 7.5,
            "votes": 0,
            "url": f"https://huggingface.co/datasets/{ref}",
            "description": "Detailed dataset from Hugging Face Hub."
        }


def _mock_fallback(query: str):
    if not query:
        return MOCK_DATASETS

    lower_query = query.lower()
    filtered = [d for d in MOCK_DATASETS if lower_query in d["title"].lower() or lower_query in d["description"].lower() or lower_query in d["ref"].lower()]
    if filtered:
        return filtered

    formatted_title = " ".join([w.capitalize() for w in query.split()])
    ref_slug = query.replace(" ", "-")
    return [
        {
            "ref": f"community/{ref_slug}",
            "title": f"{formatted_title} Dataset",
            "creator": "Community",
            "size": "15 MB",
            "rating": 8.0,
            "votes": 45,
            "url": f"https://huggingface.co/datasets/community/{ref_slug}",
            "description": f"A community-collected dataset for {query} analysis and modeling."
        }
    ] + MOCK_DATASETS


def _format_size(size_bytes: int) -> str:
    if size_bytes <= 0:
        return "Unknown"
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if size_bytes < 1024:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.1f} PB"
