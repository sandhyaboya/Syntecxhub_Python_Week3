import argparse, logging, time, json, csv
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import urllib.robotparser as robotparser

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

USER_AGENT = 'SyntecxhubBot/1.0 (+https://syntecxhub.com)'

def allowed(url):
    rp = robotparser.RobotFileParser()
    parsed = urlparse(url)
    robots_url = f'{parsed.scheme}://{parsed.netloc}/robots.txt'
    try:
        rp.set_url(robots_url)
        rp.read()
        return rp.can_fetch(USER_AGENT, url)
    except Exception as e:
        logger.warning('Could not read robots.txt (%s): %s', robots_url, e)
        return True

def extract_headlines(html, base_url):
    soup = BeautifulSoup(html, 'html.parser')
    items = []
    # common patterns: <h1>, <h2>, article > a, .headline, .title
    selectors = ['h1','h2','article a','a.story','a.headline','.headline','.title']
    found = set()
    for sel in selectors:
        for el in soup.select(sel):
            title = el.get_text(strip=True)
            href = el.get('href') or el.find('a').get('href') if el.name != 'a' and el.find('a') else None
            if href:
                href = urljoin(base_url, href)
            if title and title not in found:
                items.append({'title': title, 'url': href})
                found.add(title)
    return items

def save(items, outpath, fmt):
    if fmt == 'json':
        with open(outpath, 'w', encoding='utf-8') as f:
            json.dump(items, f, ensure_ascii=False, indent=2)
    else:
        keys = items[0].keys() if items else ['title','url']
        with open(outpath, 'w', encoding='utf-8', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=list(keys))
            writer.writeheader()
            writer.writerows(items)

def main():
    parser = argparse.ArgumentParser(description='Simple headline scraper')
    parser.add_argument('--url', required=True, help='Page URL to scrape')
    parser.add_argument('--output', default='results.json', help='Output file path')
    parser.add_argument('--format', choices=['json','csv'], default='json', help='Output format')
    parser.add_argument('--delay', type=float, default=1.0, help='Seconds to wait before fetching')
    parser.add_argument('--keyword', help='Filter headlines by keyword (case-insensitive)')
    args = parser.parse_args()

    if not allowed(args.url):
        logger.error('Fetching blocked by robots.txt. Aborting.')
        return
    logger.info('Waiting %.2fs before fetching...', args.delay)
    time.sleep(args.delay)
    headers = {'User-Agent': USER_AGENT}
    try:
        r = requests.get(args.url, headers=headers, timeout=10)
        r.raise_for_status()
    except Exception as e:
        logger.error('Request failed: %s', e)
        return
    items = extract_headlines(r.text, args.url)
    if args.keyword:
        items = [it for it in items if args.keyword.lower() in it.get('title','').lower()]
    if not items:
        logger.warning('No headlines found.')
    else:
        save(items, args.output, args.format)
        logger.info('Saved %d headlines to %s', len(items), args.output)

if __name__ == '__main__':
    main()
