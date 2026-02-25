"""
Execution Tool: Excel Generator
Takes structured competitor data and outputs an Excel spreadsheet.
"""
import pandas as pd
import json
import sys
import os

def generate_excel(data_json: str, output_path: str = "competitor_analysis.xlsx") -> str:
    """
    Parses a JSON string of competitor data and saves it to an Excel file.
    Expected data format: List of dictionaries.
    """
    try:
        data = json.loads(data_json)
        if not data:
            return "Error: No data provided."
        
        df = pd.DataFrame(data)
        df.to_excel(output_path, index=False, engine='openpyxl')
        return os.path.abspath(output_path)
    except Exception as e:
        return f"Error generating Excel: {str(e)}"

if __name__ == "__main__":
    sample_data = json.dumps([
        {"Company": "Stripe", "Pricing": "2.9% + 30c", "Revenue": "$14B", "Value Proposition": "Payments infrastructure for the internet"},
        {"Company": "PayPal", "Pricing": "3.49% + 49c", "Revenue": "$29B", "Value Proposition": "Fast, secure online payments"}
    ])
    
    # Accept json string from args or use sample
    input_data = sys.argv[1] if len(sys.argv) > 1 else sample_data
    output_file = sys.argv[2] if len(sys.argv) > 2 else "competitor_analysis.xlsx"
    
    result = generate_excel(input_data, output_file)
    print(f"Excel generated at: {result}")
