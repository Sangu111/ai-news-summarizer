import requests
from bs4 import BeautifulSoup

def scrape_bbc(limit=5):
    url = "http://feeds.bbci.co.uk/news/rss.xml"
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
    except requests.RequestException as e:
        print(f"Error fetching BBC RSS feed: {e}")
        return []

    soup = BeautifulSoup(response.content, "xml")
    items = soup.find_all("item")

    articles = []
    for item in items[:limit]:
        title = item.title.text.strip() if item.title else "No title"
        description = item.description.text.strip() if item.description else "No description"
        link = item.link.text.strip() if item.link else "No link"

        articles.append({
            "title": title,
            "content": description,
            "link": link
        })

    return articles

if __name__ == "__main__":
    news = scrape_bbc()
    print(f"Fetched {len(news)} articles")
    for n in news:
        print(n["title"])
