"""
Execution Tool: Metrics Fetcher
Fetches free company metrics for public companies using yfinance.
"""
import yfinance as yf
import json
import sys

def fetch_company_metrics(ticker: str) -> dict:
    """
    Fetches financial metrics for a given stock ticker.
    """
    try:
        stock = yf.Ticker(ticker)
        info = stock.info
        
        # Extract relevant KPI fields
        metrics = {
            "ticker": ticker,
            "company_name": info.get("shortName", "Unknown"),
            "industry": info.get("industry", "Unknown"),
            "market_cap": info.get("marketCap", "Unknown"),
            "revenue": info.get("totalRevenue", "Unknown"),
            "gross_margins": info.get("grossMargins", "Unknown"),
            "ebitda": info.get("ebitda", "Unknown"),
            "employees": info.get("fullTimeEmployees", "Unknown"),
            "website": info.get("website", "Unknown")
        }
        return metrics
    except Exception as e:
        return {"error": f"Failed to fetch metrics for {ticker}: {str(e)}"}

if __name__ == "__main__":
    ticker = sys.argv[1] if len(sys.argv) > 1 else "MSFT"
    print(json.dumps(fetch_company_metrics(ticker), indent=2))
