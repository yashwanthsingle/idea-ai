import pandas as pd
import json
import io
import requests

def parse_file_bytes(file_bytes: bytes, filename: str):
    try:
        if filename.endswith('.csv'):
            df = pd.read_csv(io.BytesIO(file_bytes))
        elif filename.endswith(('.xls', '.xlsx')):
            df = pd.read_excel(io.BytesIO(file_bytes))
        else:
            raise ValueError("Unsupported file format. Please upload a CSV or Excel file.")
            
        return _extract_metadata_and_preview(df, filename)
    except Exception as e:
        raise ValueError(f"Error parsing file: {str(e)}")

def parse_remote_url(url: str):
    try:
        # Handle GitHub URLs: convert github.com/.../blob/... to raw.githubusercontent.com
        if 'github.com' in url and '/blob/' in url:
            url = url.replace('github.com', 'raw.githubusercontent.com').replace('/blob/', '/')
            
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        # Naive check for content type or extension
        if url.endswith('.csv') or 'text/csv' in response.headers.get('Content-Type', ''):
            df = pd.read_csv(io.StringIO(response.text))
        elif url.endswith(('.xls', '.xlsx')) or 'spreadsheet' in response.headers.get('Content-Type', ''):
            df = pd.read_excel(io.BytesIO(response.content))
        else:
            # Fallback attempt to parse as CSV
            try:
                df = pd.read_csv(io.StringIO(response.text))
            except:
                raise ValueError("Could not parse data from URL. Ensure it points directly to a raw CSV or Excel file.")
                
        # Extract a recognizable name from URL
        filename = url.split('/')[-1]
        if not filename or len(filename) > 50:
            filename = "Custom_Dataset"
            
        return _extract_metadata_and_preview(df, filename)
    except Exception as e:
        raise ValueError(f"Error fetching/parsing remote URL: {str(e)}")

def _extract_metadata_and_preview(df: pd.DataFrame, title: str):
    # Take first 5 rows
    head_df = df.head(5)
    
    # Replace NaN with None for JSON serialization
    head_df = head_df.where(pd.notnull(head_df), None)
    
    preview_json = {
        "columns": list(df.columns),
        "rows": head_df.to_dict(orient='records'),
        "total_rows": len(df),
        "total_cols": len(df.columns)
    }
    
    # Calculate rough size in memory to a string
    mem_bytes = df.memory_usage(deep=True).sum()
    if mem_bytes > 1024 * 1024:
        size_str = f"{mem_bytes / (1024*1024):.1f} MB"
    else:
        size_str = f"{mem_bytes / 1024:.1f} KB"
        
    return {
        "title": title,
        "size": size_str,
        "creator": "Custom Source",
        "rating": 0.0,
        "votes": 0,
        "url": None,
        "description": f"Custom dataset with {len(df)} rows and {len(df.columns)} columns.",
        "preview_json": json.dumps(preview_json)
    }
