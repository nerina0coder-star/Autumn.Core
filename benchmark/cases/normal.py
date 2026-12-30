"""Normal: a full page with a nav bar and a 50-row product table."""
from html import escape

import dominate.tags as d
import pyhtml as h
from airium import Airium
from jinja2 import Environment
from yattag import Doc

from harness.autumn_el import El, S

TITLE = "Products"
LINKS = [(f"/section/{i}", f"Section {i}") for i in range(6)]
ROWS = [(i, f"Item <{i}> & co", f"${i * 1.25:.2f}") for i in range(50)]
HEADS = ("ID", "Name", "Price")


def _data(rows):
    return {"title": TITLE, "links": LINKS, "heads": HEADS, "rows": rows}


DATA_A = _data(ROWS)
DATA_B = _data([(i + 1, f"Thing <{i}> & co", f"${i * 2.5:.2f}") for i in range(50)])

SOURCE = ("""\
<html lang="en">
<head><meta charset="utf-8"><title>{{ title }}</title></head>
<body>
<nav class="menu"><ul>
{% for url, label in links %}
<li><a href="{{ url }}">{{ label }}</a></li>
{% endfor %}
</ul></nav>
<main id="content"><h1>{{ title }}</h1>
<table class="data"><thead><tr>
{% for head in heads %}
<th>{{ head }}</th>
{% endfor %}
</tr></thead><tbody>
{% for id, name, price in rows %}
<tr><td>{{ id }}</td><td>{{ name }}</td><td>{{ price }}</td></tr>
{% endfor %}
</tbody></table></main>
</body>
</html>
""")


def jinja_prepare(data):
    template = Environment(autoescape=True, trim_blocks=True, lstrip_blocks=True).from_string(SOURCE)
    return lambda d: template.render(**d)


class main(h.Tag):
    """pyhtml has no built-in <main>; the class name becomes the tag name."""


def pyhtml(data):
    return str(h.html(lang="en")(
        h.head(h.meta(charset="utf-8"), h.title(TITLE)),
        h.body(
            h.nav(class_="menu")(
                h.ul([h.li(h.a(href=url)(label)) for url, label in LINKS])
            ),
            main(id="content")(
                h.h1(TITLE),
                h.table(class_="data")(
                    h.thead(h.tr([h.th(x) for x in HEADS])),
                    h.tbody([h.tr(h.td(str(i)), h.td(n), h.td(p)) for i, n, p in data["rows"]]),
                ),
            ),
        ),
    ))


def yattag(data):
    doc, tag, text = Doc().tagtext()
    with tag("html", lang="en"):
        with tag("head"):
            doc.stag("meta", charset="utf-8")
            with tag("title"):
                text(TITLE)
        with tag("body"):
            with tag("nav", klass="menu"), tag("ul"):
                for url, label in LINKS:
                    with tag("li"), tag("a", href=url):
                        text(label)
            with tag("main", id="content"):
                with tag("h1"):
                    text(TITLE)
                with tag("table", klass="data"):
                    with tag("thead"), tag("tr"):
                        for head in HEADS:
                            with tag("th"):
                                text(head)
                    with tag("tbody"):
                        for row in data["rows"]:
                            with tag("tr"):
                                for value in row:
                                    with tag("td"):
                                        text(value)
    return doc.getvalue()


def airium(data):
    a = Airium(source_minify=True)
    with a.html(lang="en"):
        with a.head():
            a.meta(charset="utf-8")
            a.title(_t=escape(TITLE))
        with a.body():
            with a.nav(klass="menu"), a.ul():
                for url, label in LINKS:
                    with a.li():
                        a.a(href=url, _t=escape(label))
            with a.main(id="content"):
                a.h1(_t=escape(TITLE))
                with a.table(klass="data"):
                    with a.thead(), a.tr():
                        for head in HEADS:
                            a.th(_t=escape(head))
                    with a.tbody():
                        for row in data["rows"]:
                            with a.tr():
                                for value in row:
                                    a.td(_t=escape(str(value)))
    return str(a)


def dominate(data):
    with d.html(lang="en") as root:
        with d.head():
            d.meta(charset="utf-8")
            d.title(TITLE)
        with d.body():
            with d.nav(cls="menu"), d.ul():
                for url, label in LINKS:
                    d.li(d.a(label, href=url))
            with d.main(id="content"):
                d.h1(TITLE)
                with d.table(cls="data"):
                    with d.thead(), d.tr():
                        for head in HEADS:
                            d.th(head)
                    with d.tbody():
                        for row in data["rows"]:
                            with d.tr():
                                for value in row:
                                    d.td(value)
    return root.render(pretty=False)


def _tree(data, tag, rows, outer):
    """outer wraps the changing rows, tag builds the fixed parts."""
    return outer(
        "html",
        tag("head",
            tag("meta", attrs={"charset": "utf-8"}, closable=False),
            tag("title", data["title"])),
        outer("body",
              tag("nav",
                  tag("ul", *[tag("li", tag("a", label, attrs={"href": url}))
                              for url, label in data["links"]]),
                  cls="menu"),
              outer("main",
                    tag("h1", data["title"]),
                    outer("table",
                          tag("thead", tag("tr", *[tag("th", x) for x in data["heads"]])),
                          rows,
                          cls="data"),
                    id="content")),
        attrs={"lang": "en"},
    )


def _rows(data, tag):
    return tag("tbody", *[tag("tr", *[tag("td", str(v)) for v in row])
                          for row in data["rows"]])


def autumn_full(data):
    return _tree(data, El, _rows(data, El), El).build(production=True)


def autumn_partial_prepare(data):
    tbody = _rows(data, El)
    root = _tree(data, S, tbody, El)

    def render(d):
        for tr, row in zip(tbody.tags, d["rows"]):
            for td, value in zip(tr.tags, row):
                td.tags = [str(value)]
        return root.build(production=True)

    return render


def autumn_cached_prepare(data):
    root = _tree(data, S, _rows(data, S), S)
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
