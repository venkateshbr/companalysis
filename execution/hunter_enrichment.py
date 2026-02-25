import os
import sys
import requests
from urllib.parse import urlparse
from dotenv import load_dotenv

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
try:
    from execution.lead_models import CompanyLead
except ImportError:
    from lead_models import CompanyLead

load_dotenv()

def extract_domain(url: str) -> str:
    """Helper to extract domain from a full URL."""
    try:
        parsed_url = urlparse(url)
        # If there's no scheme, urlparse might put the domain in the path
        domain = parsed_url.netloc if parsed_url.netloc else parsed_url.path
        domain = domain.split(':')[0] # Remove ports if any
        if domain.startswith('www.'):
            domain = domain[4:]
        return domain
    except Exception:
        return url

def enrich_email(lead: CompanyLead) -> CompanyLead:
    """
    Takes a CompanyLead and queries Hunter.io for a contact email.
    If found, updates the lead inline.
    """
    api_key = os.getenv("HUNTER_API_KEY")
    if not api_key or api_key == "your_hunter_io_api_key_here":
        print("Warning: HUNTER_API_KEY missing. Skipping enrichment.")
        return lead
        
    website_url = str(lead.website)
    domain = extract_domain(website_url)
    
    endpoint = f"https://api.hunter.io/v2/domain-search?domain={domain}&api_key={api_key}&limit=1"
    
    try:
        response = requests.get(endpoint, timeout=10)
        if response.status_code == 200:
            data = response.json()
            emails = data.get('data', {}).get('emails', [])
            if emails:
                # Grab the highest confidence / first email provided
                lead.contact_email = emails[0].get('value')
        elif response.status_code == 429:
            print("Hunter API rate limit exceeded.")
        # We silently ignore other errors to not break execution
    except Exception as e:
        print(f"Error requesting hunter API for domain {domain}: {e}")
        
    return lead

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python hunter_enrichment.py <website_url>")
        sys.exit(1)
        
    # Test script standalone
    test_url = sys.argv[1]
    
    # Mock Lead
    from pydantic import HttpUrl
    test_lead = CompanyLead(
        company_name="Test Co", 
        website=test_url, 
        niche_category="Test", 
        source="Manual"
    )
    
    enriched = enrich_email(test_lead)
    print(f"Website: {test_url}")
    if enriched.contact_email:
        print(f"Found Email: {enriched.contact_email}")
    else:
        print("No email found.")
