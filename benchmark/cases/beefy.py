"""Beefy: 1,000 cards, each with attributes, escaped text and a 5-item list."""
from html import escape

import dominate.tags as d
import pyhtml as h
from airium import Airium
from jinja2 import Environment
from yattag import Doc

from harness.autumn_el import El, S

def _data(word):
    return {"cards": [
        {
            "id": f"card-{i}",
            "title": f"{word} <{i}> & friends",
            "body": f"{word} ipsum \"dolor\" sit amet. " * 4,
            "url": f"/{word}?id={i}&ref=list",
            "tags": [f"{word}-{i}-{j}" for j in range(5)],
        }
        for i in range(1000)
    ]}


DATA_A = _data("Card")
DATA_B = _data("Item")

SOURCE = ("""\
<div id="feed">
{% for c in cards %}
<article class="card" id="{{ c.id }}"><h2>{{ c.title }}</h2><p>{{ c.body }}</p><ul>
{% for t in c.tags %}
<li>{{ t }}</li>
{% endfor %}
</ul><a href="{{ c.url }}">Read more</a></article>
{% endfor %}
</div>
""")


def jinja_prepare(data):
    template = Environment(autoescape=True, trim_blocks=True, lstrip_blocks=True).from_string(SOURCE)
    return lambda d: template.render(**d)


def pyhtml(data):
    return str(h.div(id="feed")([
        h.article(class_="card", id=c["id"])(
            h.h2(c["title"]),
            h.p(c["body"]),
            h.ul([h.li(t) for t in c["tags"]]),
            h.a(href=c["url"])("Read more"),
        )
        for c in data["cards"]
    ]))


def yattag(data):
    doc, tag, text = Doc().tagtext()
    with tag("div", id="feed"):
        for c in data["cards"]:
            with tag("article", klass="card", id=c["id"]):
                with tag("h2"):
                    text(c["title"])
                with tag("p"):
                    text(c["body"])
                with tag("ul"):
                    for t in c["tags"]:
                        with tag("li"):
                            text(t)
                with tag("a", href=c["url"]):
                    text("Read more")
    return doc.getvalue()


def airium(data):
    a = Airium(source_minify=True)
    with a.div(id="feed"):
        for c in data["cards"]:
            with a.article(klass="card", id=c["id"]):
                a.h2(_t=escape(c["title"]))
                a.p(_t=escape(c["body"]))
                with a.ul():
                    for t in c["tags"]:
                        a.li(_t=escape(t))
                a.a(href=escape(c["url"]), _t="Read more")
    return str(a)


def dominate(data):
    with d.div(id="feed") as root:
        for c in data["cards"]:
            with d.article(cls="card", id=c["id"]):
                d.h2(c["title"])
                d.p(c["body"])
                with d.ul():
                    for t in c["tags"]:
                        d.li(t)
                d.a("Read more", href=c["url"])
    return root.render(pretty=False)


def _tree(data, tag):
    return tag("div", *[
        tag("article",
            tag("h2", c["title"]),
            tag("p", c["body"]),
            tag("ul", *[tag("li", t) for t in c["tags"]]),
            tag("a", "Read more", attrs={"href": c["url"]}),
            cls="card", id=c["id"])
        for c in data["cards"]
    ], id="feed")


def autumn_full(data):
    return _tree(data, El).build(production=True)


def autumn_partial_prepare(data):
    root = _tree(data, El)

    def render(d):
        for article, c in zip(root.tags, d["cards"]):
            h2, p, ul, a = article.tags
            article.identifier = c["id"]
            h2.tags = [c["title"]]
            p.tags = [c["body"]]
            for li, t in zip(ul.tags, c["tags"]):
                li.tags = [t]
            a.attributes = {"href": c["url"]}
        return root.build(production=True)

    return render


def autumn_cached_prepare(data):
    root = _tree(data, S)
    return lambda d: root.build(production=True)


# label: (prepare or None, render, input changes between calls)
PATHS = {
    "Jinja2": (jinja_prepare, None, True),
    "pyhtml": (None, pyhtml, True),
    "yattag": (None, yattag, True),
    "airium": (None, airium, True),
    "dominate": (None, dominate, True),
    "Autumn: full rebuild": (None, autumn_full, True),
    "Autumn: partial cache": (autumn_partial_prepare, None, True),
    "Autumn: unchanged input": (autumn_cached_prepare, None, False),
}
