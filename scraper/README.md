# Scraper
Simple scraper that tries to extract input fields and patterns from the Udyam page.
If scraping fails or finds nothing, the project uses the ready schema at `../schema/udyam_steps_1_2.json`.

Run:
```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
python scrape_udyam.py
```
