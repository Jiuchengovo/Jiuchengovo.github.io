"""Render course totals from the navigation and defer article images."""
from collections import Counter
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
