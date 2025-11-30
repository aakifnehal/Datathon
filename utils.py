import requests
import tempfile
import os
from urllib.parse import urlparse

def download_file(url: str) -> str:
    """
    Downloads a file from a URL to a temporary file and returns the path.
    """
    try:
        response = requests.get(url, stream=True)
        response.raise_for_status()
        
        # Try to guess extension from URL or Content-Type, default to .pdf if unknown but likely PDF based on task
        parsed_url = urlparse(url)
        path = parsed_url.path
        ext = os.path.splitext(path)[1]
        if not ext:
            content_type = response.headers.get('Content-Type', '')
            if 'pdf' in content_type:
                ext = '.pdf'
            elif 'image' in content_type:
                if 'png' in content_type:
                    ext = '.png'
                elif 'jpeg' in content_type or 'jpg' in content_type:
                    ext = '.jpg'
        
        if not ext:
            # Fallback for the specific blob storage URLs if needed, or just default to pdf
            ext = ".pdf"

        # Create a temp file
        fd, path = tempfile.mkstemp(suffix=ext)
        with os.fdopen(fd, 'wb') as tmp:
            for chunk in response.iter_content(chunk_size=8192):
                tmp.write(chunk)
        
        return path
    except Exception as e:
        raise Exception(f"Failed to download file: {str(e)}")

def cleanup_file(path: str):
    """Removes the temporary file."""
    if os.path.exists(path):
        os.remove(path)
