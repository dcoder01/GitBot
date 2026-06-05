"""
GitLab URL Crawler
Extracts all relevant URLs from:
  - https://about.gitlab.com/releases/
  - https://about.gitlab.com/whats-new/
"""
from pathlib import Path
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import json
import time

BASE_DOMAIN = "about.gitlab.com"
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (compatible; GitLabCrawler/1.0; "
        "+https://github.com/your-repo)"
    )
}

SEED_URLS = [
    "https://about.gitlab.com/releases/",
    "https://about.gitlab.com/whats-new/",
]

SKIP_PREFIXES = (
    "/ja-jp/", "/it-it/", "/fr-fr/", "/es/", "/pt-br/", "/de-de/",
)


def is_valid_url(url: str, allow_external: bool = False) -> bool:
    """Filter out non-content URLs."""
    parsed = urlparse(url)

    if parsed.scheme not in ("http", "https"):
        return False

    if not allow_external and parsed.netloc != BASE_DOMAIN:
        return False

    if not parsed.path or parsed.path == "#":
        return False

    # Skip localized URLs
    if any(parsed.path.startswith(prefix) for prefix in SKIP_PREFIXES):
        return False

    skip_extensions = (
        ".png", ".jpg", ".jpeg", ".gif", ".svg", ".ico",
        ".css", ".js", ".woff", ".woff2", ".ttf", ".pdf", ".zip"
    )
    if any(parsed.path.lower().endswith(ext) for ext in skip_extensions):
        return False

    return True


def extract_urls_from_page(page_url: str) -> list[str]:
    """Fetch a page and extract all valid links."""
    try:
        resp = requests.get(page_url, headers=HEADERS, timeout=15)
        resp.raise_for_status()
    except requests.RequestException as e:
        print(f"  [ERROR] Failed to fetch {page_url}: {e}")
        return []

    soup = BeautifulSoup(resp.text, "html.parser")
    found = set()

    for tag in soup.find_all("a", href=True):
        raw = tag["href"].strip()
        full_url = urljoin(page_url, raw)
        full_url = full_url.split("#")[0]

        if full_url and is_valid_url(full_url):
            found.add(full_url)

    return sorted(found)


def crawl_releases(base_url: str) -> dict:
    print(f"\n[Releases] Fetching index: {base_url}")
    index_urls = extract_urls_from_page(base_url)

    release_posts = [
        u for u in index_urls
        if "/releases/" in u and u != base_url
    ]

    print(f"  Found {len(release_posts)} release post links on index page.")

    all_urls = set(release_posts)

    for i, post_url in enumerate(release_posts[:50]):
        print(f"  [{i+1}/{min(len(release_posts), 50)}] Crawling: {post_url}")
        sub_urls = extract_urls_from_page(post_url)
        all_urls.update(sub_urls)
        time.sleep(0.5)

    return {
        "seed": base_url,
        "total": len(all_urls),
        "urls": sorted(all_urls),
    }


def crawl_whats_new(base_url: str) -> dict:
    print(f"\n[What's New] Fetching: {base_url}")

    json_feed_url = "https://about.gitlab.com/whats-new/whats-new.json"
    feature_urls = set()

    try:
        resp = requests.get(json_feed_url, headers=HEADERS, timeout=15)
        if resp.status_code == 200:
            data = resp.json()
            print(f"  JSON feed found with {len(data)} entries.")
            for entry in data:
                for key in ("url", "link", "href", "documentation_link"):
                    val = entry.get(key)
                    if val:
                        full = urljoin("https://about.gitlab.com", val)
                        if is_valid_url(full, allow_external=True):
                            feature_urls.add(full)
        else:
            print(f"  JSON feed not available (status {resp.status_code}).")
    except Exception as e:
        print(f"  JSON feed error: {e}")

    html_urls = extract_urls_from_page(base_url)
    feature_urls.update(html_urls)

    print(f"  Total unique URLs collected: {len(feature_urls)}")

    return {
        "seed": base_url,
        "total": len(feature_urls),
        "urls": sorted(feature_urls),
    }


def main():
    results = {}

    results["releases"] = crawl_releases("https://about.gitlab.com/releases/")
    results["whats_new"] = crawl_whats_new("https://about.gitlab.com/whats-new/")


    all_urls = set(results["releases"]["urls"]) | set(results["whats_new"]["urls"])
    project_root = Path(__file__).resolve().parent.parent
    flat_file = project_root / "data" / "asdas.txt"

    with open(flat_file, "w") as f:
        for url in sorted(all_urls):
            f.write(url + "\n")

    print(f"\n{'='*50}")
    print(f"Releases URLs   : {results['releases']['total']}")
    print(f"What's New URLs : {results['whats_new']['total']}")
    print(f"Combined unique : {len(all_urls)}")
    print(f"\nSaved to:")
    print(f"  {flat_file}  (flat list)")


if __name__ == "__main__":
    main()