from pathlib import Path

import requests
from bs4 import BeautifulSoup

SITEMAP_URL = "https://handbook.gitlab.com/sitemap.xml"

print("Downloading sitemap...")

response = requests.get(SITEMAP_URL, timeout=30)
response.raise_for_status()

soup = BeautifulSoup(response.text, "xml")

urls = []

for loc in soup.find_all("loc"):
    urls.append(loc.text.strip())

print(f"Found {len(urls)} URLs")

project_root = Path(__file__).resolve().parent.parent
output_file = project_root / "data" / "handbook_urls.txt"


with open(output_file, "w", encoding="utf-8") as f:
    for url in urls:
        f.write(url + "\n")

print(f"Saved {len(urls)} URLs to {output_file}")
print(f"File location: {output_file}")