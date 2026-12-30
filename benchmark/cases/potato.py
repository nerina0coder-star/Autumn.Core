"""Potato: one div, one heading, one paragraph."""
from html import escape

import dominate.tags as d
import pyhtml as h
from airium import Airium
from jinja2 import Environment
from yattag import Doc

from harness.autumn_el import El, S

DATA_A = {"name": "Tom & Jerry <3"}
DATA_B = {"name": "Ben & Jerry <4"}

SOURCE = (
    '<div class="card"><h1>Hello</h1><p>{{ name }}</p></div>'
)


def jinja_prepare(data):
    template = Environment(autoescape=True).from_string(SOURCE)
    return lambda d: template.render(**d)


def pyhtml(data):
    return str(h.div(class_="card")(h.h1("Hello"), h.p(data["name"])))


def yattag(data):
    doc, tag, text = Doc().tagtext()
    with tag("div", klass="card"):
        with tag("h1"):
            text("Hello")
        with tag("p"):
            text(data["name"])
    return doc.getvalue()


def airium(data):
    a = Airium(source_minify=True)
    with a.div(klass="card"):
        a.h1(_t="Hello")
        a.p(_t=escape(data["name"]))  # Airium does not escape text itself
    return str(a)


def dominate(data):
    with d.div(cls="card") as root:
        d.h1("Hello")
        d.p(data["name"])
    return root.render(pretty=False)


def autumn_full(data):
    return El("div", El("h1", "Hello"), El("p", data["name"]),
              cls="card").build(production=True)


def autumn_partial_prepare(data):
    para = El("p", data["name"])
    root = El("div", S("h1", "Hello"), para, cls="card")

    def render(d):
        para.tags = [d["name"]]
        return root.build(production=True)

    return render


def autumn_cached_prepare(data):
    root = S("div", S("h1", "Hello"), S("p", data["name"]), cls="card")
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
