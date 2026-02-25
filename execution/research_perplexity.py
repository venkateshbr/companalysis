"""
Execution Tool: Perplexity Researcher
Fetches search-augmented answers regarding competitors using the Perplexity API.
"""
import os
import json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

PERPLEXITY_API_KEY = os.getenv("PERPLEXITY_API_KEY")

def research_topic(prompt: str, model="sonar-reasoning-pro") -> str:
    """
    Submits a query to the Perplexity API and returns the textual response.
    """
    if not PERPLEXITY_API_KEY or PERPLEXITY_API_KEY.startswith("your_"):
       raise ValueError("Invalid or missing PERPLEXITY_API_KEY in .env")

    client = OpenAI(api_key=PERPLEXITY_API_KEY, base_url="https://api.perplexity.ai")
    
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": "You are a world-class business research analyst. Provide factual, concise, and structured data."},
            {"role": "user", "content": prompt}
        ]
    )
    return response.choices[0].message.content

if __name__ == "__main__":
    import sys
    # Simple test
    query = sys.argv[1] if len(sys.argv) > 1 else "What is the current main value proposition of Stripe?"
    print(f"Researching: {query}\\n")
    try:
        print(research_topic(query))
    except Exception as e:
        print(f"Error: {e}")
