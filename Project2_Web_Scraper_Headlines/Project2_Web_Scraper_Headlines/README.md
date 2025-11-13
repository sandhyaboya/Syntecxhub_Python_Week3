# Web Scraper for Headlines

**Description**
Fetch headlines from a news website using `requests` and `BeautifulSoup`.
Parses title, URL and (if available) time, and saves to JSON or CSV.
Respects `robots.txt` and supports a delay between requests.

**Files**
- `scrape.py` : Main scraper script.
- `requirements.txt`

**Usage**
```bash
python scrape.py --url https://example.com/news --output results.json --delay 1 --format json --keyword economy
```
