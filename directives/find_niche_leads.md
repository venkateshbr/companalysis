# Directive: Find Niche Leads

**Goal:** Take a user's target niche (e.g., "Boutique coffee roasters in Austin" or "B2B SaaS HR tools"), discover 20 distinct companies, and compile their Name, Website, Address, and Contact Email.

## Inputs
- `user_query` (string): The niche description provided by the user.

## Outputs
- A validated JSON array or CSV containing exactly 20 (or as close as possible to 20) leads matching the `CompanyLead` Pydantic model.

## Workflow Execution Steps

### Step 1: Query Analysis & Routing (LLM)
- Analyze the `user_query` and determine the business category (e.g., "local service", "e-commerce", "tech").
- Generate an optimized `search_term` for the discovery tool.

### Step 2: Discovery Phase
- **Tool:** Run `execution/google_maps_discovery.py`
- **Input:** `search_term`
- **Action:** This script will return an initial list of businesses (Name, Address, Website).
- *Edge Case:* If the tool fails or returns zero results, use a web search API alternative (if available) or adjust the `search_term`.

### Step 3: Data Enrichment Phase
- Loop through the discovered companies that have a valid `website`.
- **Tool 1:** Run `execution/hunter_enrichment.py`
- **Input:** `website`
- **Action:** Obtain the primary contact email for the domain.
- **Fallback Tool (Tool 2):** If Hunter.io returns no email, run `execution/web_scraper.py` on the website URL to scrape for publicly visible emails or contact page details.

### Step 4: Validation & Output
- Validate the aggregated list of companies against the `LeadList` Pydantic schema in `execution/lead_models.py`.
- Filter out businesses that do not have at least a Website and an Email (unless the user explicitly permits partial leads).
- Format and output the final top 20 leads into a CSV file (e.g., `leads_<niche_slug>.csv`).

## Edge Cases and Error Handling
- **Missing Data:** If Google Maps provides no website, discard the lead (a website is mandatory for finding emails).
- **API Limits:** If Hunter.io rate limits are hit, exclusively use `web_scraper.py`.
- **Validation Errors:** If Pydantic throws a `ValidationError` from an execution script, log the error and skip that specific lead rather than failing the whole job.
