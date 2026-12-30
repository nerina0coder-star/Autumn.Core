"""Compares HTML while ignoring whitespace."""
from html.parser import HTMLParser


class _Canonical(HTMLParser):
    """Reduces HTML to tags, attributes and text, ignoring whitespace."""

    def __init__(self):
        super().__init__()
        self.events = []
        self.text = []

    def _flush(self):
        text = " ".join("".join(self.text).split())
        if text:
            self.events.append(("text", text))
        self.text = []

    def handle_starttag(self, tag, attrs):
        self._flush()
        self.events.append(("start", tag, sorted(attrs)))

    def handle_endtag(self, tag):
        self._flush()
        if tag not in ("meta", "input", "br", "img", "link", "hr"):
            self.events.append(("end", tag))

    def handle_data(self, data):
        self.text.append(data)


def canonical(html):
    parser = _Canonical()
    parser.feed(html)
    parser.close()
    parser._flush()
    return parser.events
