import asyncio
import aiohttp
import json
import os
import re
from bs4 import BeautifulSoup
from urllib.parse import urlparse
from pathlib import Path

# =========================
# CONFIG
# =========================

project_root = Path(__file__).resolve().parent.parent
OUTPUT_DIR = str(project_root / "data" / "extracted_json")
FAILED_URLS_FILE = str(project_root / "data" / "failed_urls.txt")

MAX_CONCURRENT_REQUESTS = 10

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/125.0.0.0 Safari/537.36"
    )
}

# =========================
# URL READER
# =========================

def read_urls_from_file(filepath):
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            urls = [
                line.strip()
                for line in f
                if line.strip()
            ]

        print(f"Loaded {len(urls)} URLs")
        return urls

    except Exception as e:
        print(f"Failed to read URL file: {e}")
        return []


# =========================
# HTML EXTRACTION
# =========================

def extract_main_content(html):

    soup = BeautifulSoup(html, "lxml")

    for tag in soup([
        "script",
        "style",
        "nav",
        "header",
        "footer",
        "aside",
        "form",
        "noscript"
    ]):
        tag.decompose()

    main = (
        soup.find("main")
        or soup.find("article")
        or soup.find(role="main")
        or soup.body
    )

    if not main:
        return ""

    text = main.get_text(
        separator="\n",
        strip=True
    )

    text = re.sub(
        r"\n\s*\n+",
        "\n\n",
        text
    )

    return text


def extract_title(html):

    soup = BeautifulSoup(html, "lxml")

    h1 = soup.find("h1")

    if h1:
        return h1.get_text(strip=True)

    title = soup.find("title")

    if title:
        return title.get_text(strip=True)

    return "Untitled"


# =========================
# FILE NAMING
# =========================

def url_to_filename(url):

    parsed = urlparse(url)

    path = parsed.path.strip("/")

    if not path:
        path = "home"

    filename = re.sub(
        r"[^a-zA-Z0-9_-]",
        "_",
        path
    )

    return filename + ".json"


# =========================
# SCRAPER
# =========================

async def process_url(
    session,
    semaphore,
    url
):

    async with semaphore:

        MAX_RETRIES = 3

        for attempt in range(MAX_RETRIES):

            try:

                async with session.get(url) as response:

                    if response.status != 200:
                        raise Exception(
                            f"HTTP {response.status}"
                        )

                    content_type = response.headers.get(
                        "content-type",
                        ""
                    )

                    if "text/html" not in content_type:
                        return

                    html = await response.text()

                    title = extract_title(html)

                    text = extract_main_content(html)

                    if len(text) < 100:
                        print(
                            f"Skipping low-content page: {url}"
                        )
                        return

                    data = {
                        "url": url,
                        "title": title,
                        "text": text
                    }

                    filename = url_to_filename(url)

                    filepath = os.path.join(
                        OUTPUT_DIR,
                        filename
                    )

                    with open(
                        filepath,
                        "w",
                        encoding="utf-8"
                    ) as f:

                        json.dump(
                            data,
                            f,
                            ensure_ascii=False,
                            indent=2
                        )

                    print(f"Saved: {filename}")

                    return

            except Exception as e:

                if attempt < MAX_RETRIES - 1:

                    wait_time = 2 ** attempt

                    print(
                        f"Retry {attempt + 1}/3: {url}"
                    )

                    await asyncio.sleep(wait_time)

                else:

                    print(
                        f"Failed after 3 attempts: {url}"
                    )

                    print(e)

                    with open(
                        FAILED_URLS_FILE,
                        "a",
                        encoding="utf-8"
                    ) as f:
                        f.write(url + "\n")


# =========================
# MAIN SCRAPER
# =========================

async def scrape_urls(urls):

    os.makedirs(
        OUTPUT_DIR,
        exist_ok=True
    )

    semaphore = asyncio.Semaphore(
        MAX_CONCURRENT_REQUESTS
    )

    connector = aiohttp.TCPConnector(
        limit=20,
        limit_per_host=10,
        ssl=False
    )

    timeout = aiohttp.ClientTimeout(
        total=30
    )

    async with aiohttp.ClientSession(
        headers=HEADERS,
        connector=connector,
        timeout=timeout
    ) as session:

        tasks = [
            process_url(
                session,
                semaphore,
                url
            )
            for url in urls
        ]

        await asyncio.gather(*tasks)

# =========================
# ENTRY POINT
# =========================

if __name__ == "__main__":

    input_file = input(
        "Enter path to URL file: "
    ).strip()

    if not os.path.exists(input_file):
        print(
            f"File not found: {input_file}"
        )
        exit()

    urls = read_urls_from_file(
        input_file
    )

    if not urls:
        print("No URLs found")
        exit()

    asyncio.run(
        scrape_urls(urls)
    )

    print("\nScraping completed.")