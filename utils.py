import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from config import HEADERS

def get_session_with_retries():
    session = requests.Session()
    retries = Retry(total=3, backoff_factor=0.3, status_forcelist=[500, 502, 503, 504])
    adapter = HTTPAdapter(max_retries=retries)
    session.mount("http://", adapter)
    session.mount("https://", adapter)
    return session

session = get_session_with_retries()

def safe_get(url, timeout=10):
    try:
        response = session.get(url, headers=HEADERS, timeout=timeout)
        response.raise_for_status()
        return response
    except requests.RequestException as e:
        print(f"[!] Error fetching {url}: {e}")
        return None
