"""Check the generated Pages artifact, including VitePress clean URLs."""
import json
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from xml.etree import ElementTree

root = Path(__file__).resolve().parent / "dist"
origin = "https://docs.agentbox.id/"
sitemap = ElementTree.parse(root / "sitemap.xml")
urls = [node.text for node in sitemap.findall("{*}url/{*}loc")]
assert urls and len(urls) == len(set(urls)), "Empty or duplicate sitemap entries"
assert f"Sitemap: {origin}sitemap.xml" in (root / "robots.txt").read_text()


class Page(HTMLParser):
    def __init__(self, file):
        super().__init__()
        self.links = []
        self.meta = {}
        self.canonical = []
        self.schema = []
        self.in_schema = False
        self.feed(file.read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == "link" and attributes.get("rel") == "canonical":
            self.canonical.append(attributes["href"])
        if tag == "meta":
            key = attributes.get("property") or attributes.get("name")
            self.meta[key] = attributes.get("content")
        if tag == "script":
            self.in_schema = attributes.get("type") == "application/ld+json"
        if tag == "a" and "href" in attributes:
            self.links.append(attributes["href"])

    def handle_endtag(self, tag):
        if tag == "script":
            self.in_schema = False

    def handle_data(self, data):
        if self.in_schema:
            self.schema.append(json.loads(data))


indexed = set()
descriptions = set()
for file in root.rglob("*.html"):
    path = file.relative_to(root).as_posix()
    if path == "404.html":
        continue
    url = origin + (path.removesuffix("index.html") if file.name == "index.html"
                    else path.removesuffix(".html"))
    page = Page(file)
    if "noindex" in page.meta.get("robots", ""):
        assert url not in urls, url
        continue
    indexed.add(url)
    assert page.canonical == [url] and page.meta["og:url"] == url, url
    summary = page.meta["description"]
    assert summary and summary not in descriptions and summary == page.meta["og:description"], url
    descriptions.add(summary)
    image = page.meta["og:image"]
    assert image.startswith(origin) and image == page.meta["twitter:image"], url
    assert (root / image.removeprefix(origin)).is_file(), image
    schema, = page.schema
    assert schema["url"] == url and schema["image"] == image, url
    if schema["@type"] in ("BlogPosting", "TechArticle"):
        assert schema["headline"] and schema["datePublished"], url
    for href in page.links:
        target = urljoin(url, href)
        if target.startswith(origin):
            local = urlsplit(target).path.lstrip("/")
            if not local or local.endswith("/"):
                local += "index"
            assert (root / local).is_file() or (root / (local + ".html")).is_file(), (url, href)

assert indexed == set(urls), indexed.symmetric_difference(urls)
print(f"Verified metadata and internal links for {len(indexed)} sitemap URLs.")
