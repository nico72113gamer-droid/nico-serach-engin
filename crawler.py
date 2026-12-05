import json
import time
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
import requests


def is_valid_url(url):
    parsed = urlparse(url)
    return bool(parsed.netloc) and bool(parsed.scheme)


def crawl(seed_url, max_pages=15):
    to_visit = [seed_url]
    visited = set()
    database = {}

    print(f"🕵️ Starting crawl at: {seed_url}")

    while to_visit and len(visited) < max_pages:
        current_url = to_visit.pop(0)

        if current_url in visited:
            continue

        try:
            # Respect servers by adding a tiny delay
            time.sleep(0.5)
            response = requests.get(
                current_url, timeout=5, headers={"User-Agent": "MyToyEngine/1.0"}
            )

            if response.status_code != 200 or "text/html" not in response.headers.get(
                "Content-Type", ""
            ):
                continue

            soup = BeautifulSoup(response.text, "html.parser")
            visited.add(current_url)
            print(f" Crawled ({len(visited)}/{max_pages}): {current_url}")

            # Extract data
            title = soup.title.string.strip() if soup.title else current_url
            # Grab raw page text
            text_content = soup.get_text(separator=" ", strip=True)

            # Store in local database dict
            database[current_url] = {"title": title, "text": text_content}

            # Find outward links to grow search index
            for link_tag in soup.find_all("a", href=True):
                href = link_tag["href"]
                full_url = urljoin(current_url, href)
                # Clean links and keep them inside valid web structures
                full_url = full_url.split("#")[0]  # remove anchors

                if is_valid_url(full_url) and full_url not in visited:
                    to_visit.append(full_url)

        except Exception as e:
            print(f"❌ Failed to crawl {current_url}: {e}")

    # Save documents locally
    with open("web_cache.json", "w", encoding="utf-8") as f:
        json.dump(database, f, indent=4)

    print("\n Crawling complete! Saved data to 'web_cache.json'")


if __name__ == "__main__":
    # Feel free to change the seed URL to any blog or documentation site
    crawl("https://wikipedia.org", max_pages=10)
