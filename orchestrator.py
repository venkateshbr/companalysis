"""
Layer 2: Orchestration

This is the system's entry point for intelligent routing.
Responsibilities:
- Read directives from `directives/`
- Call execution tools in `execution/`
- Handle errors and self-anneal
- Ask for user clarification when necessary
- Update directives with learnings
"""

import os
import sys
import json
from dotenv import load_dotenv

# Import our Execution Tools
from execution.research_perplexity import research_topic
from execution.fetch_metrics import fetch_company_metrics
from execution.generate_excel import generate_excel
from execution.generate_deck import generate_deck

load_dotenv()

def main():
    print("Orchestrator initialized. Processing Competitor Analysis Directive.\\n")
    if len(sys.argv) < 2:
        print("Usage: python orchestrator.py <TARGET_URL_OR_NAME>")
        sys.exit(1)
        
    target_input = sys.argv[1]
    
    print(f"--- [Step 1] Target Identification ---")
    prompt_target = f"Analyze the company/product at this URL or name: {target_input}. What is their core product and main value proposition? Respond in a short paragraph."
    target_info = research_topic(prompt_target)
    print(f"Target Info: {target_info}\\n")
    
    print(f"--- [Step 2] Competitor Discovery ---")
    prompt_comps = f"Based on this product info: '{target_info}', list the top 3 direct competitors. Return ONLY a comma-separated list of their names, nothing else."
    comps_csv = research_topic(prompt_comps)
    competitors = [c.strip() for c in comps_csv.split(',') if c.strip()]
    print(f"Found Competitors: {competitors}\\n")
    
    print(f"--- [Step 3] Data Gathering ---")
    final_data = []
    
    def gather_for_company(company_name):
        print(f"  -> Gathering data for {company_name}...")
        
        # 1. Try Yahoo Finance for Ticker and basic metrics
        prompt_ticker = f"What is the stock ticker for {company_name}? If it is a private company, reply 'PRIVATE'. Reply with ONLY the ticker symbol or 'PRIVATE'."
        ticker_res = research_topic(prompt_ticker).strip()
        
        revenue = "Unknown"
        if "PRIVATE" not in ticker_res.upper() and len(ticker_res) < 8:
            # clean up ticker (e.g. sometimes it returns $MSFT or NASDAQ:MSFT)
            clean_ticker = ticker_res.split(':')[-1].replace('$', '').strip()
            metrics = fetch_company_metrics(clean_ticker)
            if "error" not in metrics and metrics.get("revenue") != "Unknown":
                rev_val = metrics.get("revenue")
                if isinstance(rev_val, (int, float)):
                    revenue = f"${rev_val:,.2f}"
                else:
                    revenue = str(rev_val)
                    
        # 2. Use Perplexity for qualitative metrics + fallback revenue
        perplex_prompt = f"""For the company {company_name}, provide the following in exact JSON format:
{{
    "Company": "{company_name}",
    "Pricing": "Summarize their pricing model in 1 sentence",
    "Revenue": "Estimated annual revenue (Provide standard number like $100M. If unknown, guess based on funding or say Unknown)",
    "Value Proposition": "Their main value prop in 1 sentence"
}}
Output ONLY valid JSON without any markdown formatting blocks.
"""
        try:
            res_json_str = research_topic(perplex_prompt).strip()
            # Clean markdown block if present
            if res_json_str.startswith("```json"):
                res_json_str = res_json_str[7:]
            if res_json_str.startswith("```"):
                res_json_str = res_json_str[3:]
            if res_json_str.endswith("```"):
                res_json_str = res_json_str[:-3]
                
            comp_data = json.loads(res_json_str.strip())
            
            # Use Yahoo Finance Revenue if Perplexity didn't find a good one
            if revenue != "Unknown" and (comp_data.get("Revenue") == "Unknown" or not comp_data.get("Revenue")):
                comp_data["Revenue"] = revenue
                
            return comp_data
        except Exception as e:
            print(f"     Failed to parse JSON for {company_name}. Using fallback.")
            return {"Company": company_name, "Pricing": "Unknown", "Revenue": revenue, "Value Proposition": "Unknown"}

    # Gather data for competitors
    for comp in competitors:
        final_data.append(gather_for_company(comp))
        
    print(f"\\n--- [Step 4 & 5] Artifact Generation ---")
    json_str = json.dumps(final_data, indent=2)
    
    excel_path = generate_excel(json_str)
    deck_path = generate_deck(json_str, target_product=target_input)
    
    print(f"\\nSuccess!")
    print(f"Data Extracted:\\n{json_str}\\n")
    print(f"Excel Report: {excel_path}")
    print(f"Slide Deck: {deck_path}")

if __name__ == "__main__":
    main()
