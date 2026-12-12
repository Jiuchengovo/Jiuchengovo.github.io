"""Render course totals and article metadata, and defer article images."""
from collections import Counter
from html.parser import HTMLParser
import re

from markdown.extensions import Extension
from markdown.treeprocessors import Treeprocessor


class ArticleImages(Treeprocessor):
    def run(self, root):
        for image in root.iter("img"):
            image.attrib.setdefault("loading", "lazy")
            image.attrib.setdefault("decoding", "async")


class ArticleExtension(Extension):
    def extendMarkdown(self, md):
        md.treeprocessors.register(ArticleImages(md), "article_images", 1)


def on_config(config):
    config.markdown_extensions.append(ArticleExtension())
    return config


def on_nav(nav, config, files):
    # Only published navigation entries count, excluding course landing pages.
    totals = Counter(
        entry.file.src_uri.split("/")[1]
        for entry in nav.pages
        if entry.file.src_uri.startswith("study/") and entry.file.name != "index"
    )
    config.extra["course_counts"] = totals


def on_page_markdown(markdown, page, config, files):
    if page.file.src_uri == "study/index.md":
        counts = config.extra["course_counts"]
        return re.sub(r"{{count:([a-z-]+)}}", lambda m: str(counts[m[1]]), markdown)


class ProseCounter(HTMLParser):
    """Count each Han character and each Latin word or number once."""

    def __init__(self):
        super().__init__()
        self.count = 0
        self.skip = None

    def handle_starttag(self, tag, attrs):
        if self.skip:
            return
        if tag in {"pre", "script", "style"} or (
            tag in {"div", "span"} and "arithmatex" in dict(attrs).get("class", "").split()
        ):
            self.skip = tag

    def handle_endtag(self, tag):
        if self.skip == tag:
            self.skip = None

    def handle_data(self, data):
        if not self.skip:
            self.count += len(re.findall(r"[\u3400-\u9fff]|[A-Za-z0-9]+", data))


def on_page_content(html, page, config, files):
    if page.file.name == "index" or not page.file.src_uri.startswith(("study/", "diaries/")):
        return html

    title, end, body = html.partition("</h1>")
    if not end:
        return html
    counter = ProseCounter()
    counter.feed(body)
    counter.close()
    if not counter.count:
        return html
    meta = f'<div class="article-length">约 {counter.count:,} 字</div>'
    return title + end + meta + body
