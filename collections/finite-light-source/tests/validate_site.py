from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
HTML = ROOT / "index.html"


class SiteParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []
        self.links = []
        self.blank_links_without_rel = []
        self.images_without_alt = []

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        element_id = values.get("id")
        if element_id:
            self.ids.append(element_id)
        for attribute in ("href", "src"):
            value = values.get(attribute)
            if value:
                self.links.append((tag, attribute, value))
        if tag == "a" and values.get("target") == "_blank":
            rel = set((values.get("rel") or "").split())
            if "noopener" not in rel:
                self.blank_links_without_rel.append(values.get("href", ""))
        if tag == "img" and not values.get("alt"):
            self.images_without_alt.append(values.get("src", ""))


def main():
    parser = SiteParser()
    parser.feed(HTML.read_text(encoding="utf-8"))

    duplicates = sorted(name for name, count in Counter(parser.ids).items() if count > 1)
    assert not duplicates, f"duplicate ids: {duplicates}"
    assert not parser.blank_links_without_rel, parser.blank_links_without_rel
    assert not parser.images_without_alt, parser.images_without_alt

    id_set = set(parser.ids)
    missing_anchors = []
    missing_files = []
    for _, _, value in parser.links:
        if value.startswith("#"):
            if value != "#" and value[1:] not in id_set:
                missing_anchors.append(value)
            continue
        parsed = urlparse(value)
        if parsed.scheme or value.startswith("//") or value.startswith("data:"):
            continue
        local_path = ROOT / parsed.path
        if not local_path.exists():
            missing_files.append(value)

    assert not missing_anchors, f"missing anchors: {sorted(set(missing_anchors))}"
    assert not missing_files, f"missing local files: {sorted(set(missing_files))}"
    print(
        f"validated {len(parser.ids)} ids, {len(parser.links)} links/resources, "
        "all anchors and local assets resolved"
    )


if __name__ == "__main__":
    main()
