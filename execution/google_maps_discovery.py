import os
import sys
import googlemaps
from dotenv import load_dotenv

# Ensure we can import from execution.lead_models
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
try:
    from execution.lead_models import CompanyLead
except ImportError:
    # Fallback if run directly and pathing changes
    from lead_models import CompanyLead

load_dotenv()

def find_businesses(search_term: str, category: str = "local_service", max_results: int = 20) -> list[CompanyLead]:
    """
    Given a search term (e.g., 'plumbers in seattle'), queries Google Places API
    and returns a list of CompanyLead objects containing names, addresses, and websites.
    """
    api_key = os.getenv("GOOGLE_MAPS_API_KEY")
    if not api_key or api_key == "your_google_maps_api_key_here":
        print("Error: GOOGLE_MAPS_API_KEY is missing from environment variables.")
        return []

    gmaps = googlemaps.Client(key=api_key)
    leads = []
    
    # Text Search API
    try:
        places_result = gmaps.places(query=search_term)
        
        # We may need multiple pages if we want strictly 20, but one page is usually ~20 results.
        # For this execution script, we keep it simple and grab the first page.
        results = places_result.get('results', [])
        
        for place in results:
            if len(leads) >= max_results:
                break
                
            place_id = place.get('place_id')
            if not place_id:
                continue
                
            # Perform Place Details to get the website
            details = gmaps.place(place_id, fields=['name', 'formatted_address', 'website'])
            details_result = details.get('result', {})
            
            website = details_result.get('website')
            
            # According to directive, discard if no website is found
            if not website:
                continue
                
            company_name = details_result.get('name', 'Unknown')
            address = details_result.get('formatted_address')
            
            lead = CompanyLead(
                company_name=company_name,
                website=website,
                niche_category=category,
                address=address,
                contact_email=None,  # Handled by downstream enrichers
                source="Google Maps"
            )
            leads.append(lead)
            
    except Exception as e:
        print(f"Error calling Google Maps API: {e}")
        
    return leads

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python google_maps_discovery.py <search_term>")
        sys.exit(1)
    
    query = sys.argv[1]
    print(f"Searching Google Maps for: {query}")
    results = find_businesses(query)
    for idx, g_lead in enumerate(results, 1):
        print(f"{idx}. {g_lead.company_name} - {g_lead.website} ({g_lead.address})")
