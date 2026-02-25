from pydantic import BaseModel, HttpUrl, EmailStr, Field
from typing import List, Optional

class CompanyLead(BaseModel):
    """
    Core data structure for a single lead. 
    Strict validation ensures deterministic downstream processing.
    """
    company_name: str = Field(description="The name of the company")
    website: HttpUrl = Field(description="The primary website URL of the company")
    niche_category: str = Field(description="Category of the business (e.g., tech, ecommerce, service)")
    address: Optional[str] = Field(default=None, description="The physical address of the company, if available")
    contact_email: Optional[EmailStr] = Field(default=None, description="The primary contact email address")
    source: str = Field(default="Unknown", description="Where this lead was primarily discovered (e.g., Google Maps, Search)")
    
    class Config:
        str_strip_whitespace = True

class LeadList(BaseModel):
    """
    The final output schema expected from the orchestrator.
    """
    target_niche: str = Field(description="The query or niche target used to generate this list")
    leads: List[CompanyLead] = Field(description="List of standardized company leads")
    total_found: int = Field(description="Total number of valid leads compiled")

class QueryRoutingPlan(BaseModel):
    """
    Used by the Orchestrator LLM to decide the execution plan.
    """
    category: str = Field(description="Classified business category (e.g., 'local_service', 'b2b_tech')")
    recommended_discovery_tool: str = Field(description="The recommended script to run first (e.g., 'google_maps_discovery.py')")
    optimized_search_term: str = Field(description="The specific search phrase to pass to the discovery tool")
