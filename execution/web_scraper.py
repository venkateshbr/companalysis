import re
import requests
from bs4 import BeautifulSoup
from pydantic import HttpUrl

def scrape_for_email(url: str) -> str | None:
    """
    A fallback method to scrape a website and find an email address.
    Searches the homepage, and optionally a /contact page.
    """
    url_str = str(url)
    if not url_str.startswith('http'):
        url_str = 'http://' + url_str
        
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    
    email_regex = re.compile(r"([a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+)")
    
    pages_to_check = [url_str, url_str.rstrip('/') + '/contact', url_str.rstrip('/') + '/about']
    
    found_email = None
    
    for page in pages_to_check:
        try:
            response = requests.get(page, headers=headers, timeout=5)
            if response.status_code != 200:
                continue
                
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Find explicitly linked mailto addresses first
            for a in soup.find_all('a', href=True):
                if a['href'].startswith('mailto:'):
                    email = a['href'].replace('mailto:', '').split('?')[0].strip()
                    if email_regex.match(email):
                        return email
                        
            # Regex scan the text of the page
            page_text = soup.get_text()
            matches = email_regex.findall(page_text)
            
            # Filter out common false positives (like image names .png@ etc)
            valid_matches = [m for m in matches if not m.endswith(('png', 'jpg', 'jpeg', 'gif', 'webp'))]
            
            if valid_matches:
                return valid_matches[0]
                
        except Exception:
            # We fail silently so we don't break the build if a site implies a timeout
            continue
            
    return None

if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Usage: python web_scraper.py <website_url>")
        sys.exit(1)
        
    test_url = sys.argv[1]
    print(f"Scraping {test_url} for email...")
    email = scrape_for_email(test_url)
    if email:
        print(f"Found Email: {email}")
    else:
        print("No email found.")
