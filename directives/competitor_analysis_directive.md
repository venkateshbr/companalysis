# Competitor Analysis Directive

**Goal:** Given a target company URL, analyze its product, find 3-5 top competitors, capture their financial/operating metrics and value propositions, and output an Excel sheet and a Slide Deck summarizing the landscape.

**Input:** URL of the target product/company.

**Process:**
1. **Target Identification:**
   - Use `execution/research_perplexity.py` to identify the core product and value proposition of the provided URL.
   
2. **Competitor Discovery:**
   - Use `execution/research_perplexity.py` to find the top 3-5 direct competitors based on the identified product.

3. **Data Gathering (Per-Competitor + Target):**
   - For public competitors, try using `execution/fetch_metrics.py` (via yfinance) to get market cap, revenue, and employee counts.
   - For private companies or missing data from yfinance, use `execution/research_perplexity.py` to estimate revenue, pricing models, and key value propositions.
   - Specifically capture: `Company`, `Pricing`, `Revenue`, `Value Proposition`.

4. **Data Structuring:**
   - Aggregate all gathered data into a strictly valid JSON array of dictionaries. Example format:
     `[{"Company": "...", "Pricing": "...", "Revenue": "...", "Value Proposition": "..."}]`

5. **Artifact Generation:**
   - Pass the JSON array to `execution/generate_excel.py` to create the spreadsheet.
   - Pass the JSON array and the target product name to `execution/generate_deck.py` to create the slide deck.

**Handling Errors / Edge Cases:**
- If `fetch_metrics.py` fails (e.g., you guess the ticker wrong or it's a private company), fall back to `research_perplexity.py`.
- Ensure JSON passed to the Generators strictly contains only the valid array with no markdown blocks if possible, or handle markdown blocks correctly in orchestration.
