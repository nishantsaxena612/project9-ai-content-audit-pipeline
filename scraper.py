import requests
from bs4 import BeautifulSoup
from pyairtable import Api
from dotenv import load_dotenv
import os
import time

load_dotenv()

api = Api(os.getenv("AIRTABLE_API_KEY"))
table = api.table(os.getenv("AIRTABLE_BASE_ID"), "afaqs Audit")

ARTICLES = [
    {"url": "https://www.afaqs.com/news/advertising/oppo-taps-kl-rahul-for-f33-series-campaign-11721754", "category": "Advertising"},
    {"url": "https://www.afaqs.com/news/advertising/casio-india-launches-baisakhi-campaign-for-ltp-sn6-watch-series-11721164", "category": "Advertising"},
    {"url": "https://www.afaqs.com/news/advertising/galgotias-university-issues-print-ad-post-ai-summit-controversy-11701539", "category": "Advertising"},
    {"url": "https://www.afaqs.com/news/advertising/dentsu-india-partners-iwmbuzz-for-multi-year-ott-awards-and-report-initiative-11508160", "category": "Media"},
    {"url": "https://www.afaqs.com/news/advertising/mediakart-joins-goafest-2026-as-co-presenting-sponsor-11711106", "category": "Media"},
    {"url": "https://www.afaqs.com/afaqs-live-events/afaqs-marketers-excellence-awards-2026-set-to-spotlight-indias-most-impactful-brand-storytelling-11435880", "category": "Marketing"},
    {"url": "https://www.afaqs.com/news/advertising/india-gate-introduces-classic-biryani-masala-with-new-campaign-11217468", "category": "Marketing"},
    {"url": "https://www.afaqs.com/news/advertising/casio-india-launches-baisakhi-campaign-for-ltp-sn6-watch-series-11721164", "category": "Digital"},
]

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}

def scrape_article(url):
    try:
        response = requests.get(url, headers=HEADERS, timeout=10)
        soup = BeautifulSoup(response.text, "html.parser")

        title = ""
        title_tag = soup.find("h1")
        if title_tag:
            title = title_tag.get_text(strip=True)

        content = ""
        for class_name in ["story-content", "article-content", "content-body", "article__body", "detail_body", "entry-content"]:
            body = soup.find("div", class_=class_name)
            if body:
                paragraphs = body.find_all("p")
                content = "\n\n".join([p.get_text(strip=True) for p in paragraphs if p.get_text(strip=True)])
                break

        if not content:
            all_p = soup.find_all("p")
            content = "\n\n".join([p.get_text(strip=True) for p in all_p if len(p.get_text(strip=True)) > 80])

        return title, content[:5000]

    except Exception as e:
        print("Error: " + str(e))
        return None, None

def main():
    print("afaqs Audit Scraper")
    print("Articles to scrape: " + str(len(ARTICLES)))
    print("=========================================")
    saved = 0
    for item in ARTICLES:
        print("Scraping: " + item["url"][-60:])
        title, content = scrape_article(item["url"])

        if not content or len(content) < 100:
            print("Could not extract content - skipping")
            continue

        record = table.create({
            "Article Title": title[:255] if title else "No title found",
            "Source URL": item["url"],
            "Category": item["category"],
            "Original Content": content,
            "Status": "scraped"
        })

        print("Saved: " + (title[:60] if title else "No title") + " (" + str(len(content)) + " chars)")
        saved += 1
        time.sleep(2)

    print("=========================================")
    print("Done. " + str(saved) + " of " + str(len(ARTICLES)) + " articles saved.")

if __name__ == "__main__":
    main()