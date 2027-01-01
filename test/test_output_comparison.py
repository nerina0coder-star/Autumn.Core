import unittest

from Autumn import new
from Autumn.Tag.Enums import Language
from Autumn.Tag.Enums.Meta import AsAttribute, LinkType, ScriptType
from Autumn.Tag.Meta import Cdn, Link, MetaTag, Script, ScriptUnavailable, Title


class OutputComparisonTests(unittest.TestCase):
    def setUp(self):
        self.base = new()

        class Element(self.base.tag.Tag):
            def __init__(self, name, *children, closable=True, **attributes):
                self.name = name
                self.closable = closable
                self.tags = list(children)
                self.attributes = attributes
                super().__init__()

        self.el = Element

    def test_empty_closable_tag(self):
        self.assertEqual(self.el("div").build(), "<div></div>")

    def test_void_tag_ignores_children(self):
        self.assertEqual(self.el("br", "ignored", closable=False).build(), "<br>")

    def test_mixed_text_and_tag_children_keep_order(self):
        tag = self.el("p", "a ", self.el("b", "bold"), " z")
        self.assertEqual(tag.build(), "<p>a <b>bold</b> z</p>")

    def test_attribute_value_is_escaped(self):
        tag = self.el("a", title='"<&\'>')
        self.assertEqual(tag.build(), '<a title="&#34;&lt;&amp;&#39;&gt;"></a>')

    def test_boolean_and_none_attributes(self):
        tag = self.el("input", closable=False, disabled=True, checked=False, value=None, size=0)
        self.assertEqual(tag.build(), '<input disabled size="0">')

    def test_class_id_and_attribute_order(self):
        tag = self.el("div", lang="en")
        tag.classes = ["one", "two"]
        tag.identifier = "main"
        self.assertEqual(tag.build(), '<div class="one two" id="main" lang="en"></div>')

    def test_unsafe_characters_are_stripped_from_tag_name(self):
        self.assertEqual(self.el("d i<v>", "x").build(), "<div>x</div>")

    def test_script_content_is_not_escaped(self):
        tag = self.el("script", "if (a < b && c > d) {}")
        self.assertEqual(tag.build(), "<script>if (a < b && c > d) {}</script>")

    def test_comment_is_escaped(self):
        comment = self.base.tag.comment("a --> <b>")
        self.assertEqual(comment.build(), "<!-- a --&gt; &lt;b&gt; -->")

    def test_meta_name_content_uses_separator(self):
        meta = MetaTag(name="keywords", content=["a", "b", "c"], sep=";")
        self.assertEqual(meta.build(), '<meta name="keywords" content="a;b;c">')

    def test_link_with_multiple_types_and_as_attribute(self):
        link = Link("/f.woff2", [LinkType.ALTERNATE, "preload"], as_=AsAttribute.FONT)
        self.assertEqual(link.build(), '<link href="/f.woff2" rel="alternate preload" as="font">')

    def test_module_script(self):
        script = Script("/app.js", ScriptType.MODULE)
        self.assertEqual(script.build(), '<script src="/app.js" type="module"></script>')

    def test_style_cdn_renders_as_link(self):
        cdn = Cdn("style", "/a.css")
        self.assertEqual(cdn.build(), '<link href="/a.css" rel="stylesheet">')

    def test_noscript_and_title(self):
        tag = ScriptUnavailable(Title("A & B"))
        self.assertEqual(tag.build(), "<noscript><title>A &amp; B</title></noscript>")

    def test_full_page(self):
        page = self.base.page.new("Home")
        page.tag(self.el("body", self.el("h1", "Hi")))
        self.assertEqual(
            page.build(),
            '<!DOCTYPE html><html lang="en" dir="auto"><head><meta charset="UTF-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1.0">'
            "<title>Home</title></head><body><h1>Hi</h1></body></html>",
        )

    def test_page_language_enum_and_direction(self):
        page = self.base.page.Page("x", direction="rtl", language=Language.ARABIC)
        self.assertTrue(page.build().startswith('<!DOCTYPE html><html lang="ar" dir="rtl">'))

    def test_style_holder_important(self):
        class Color(self.base.style.holder):
            def __init__(self):
                self.name = "color"
                self.value = "red"
                self.important = True
                super().__init__()

        self.assertEqual(Color().build(), "color:red!important;")

    def test_style_with_names_classes_and_identifiers(self):
        class Rule(self.base.style.Style):
            def __init__(self):
                self.name = ["h1", "h2"]
                self.classes = ["big", "bold"]
                self.identifier = ["top"]
                self.styles = ["margin:0;", "padding:0;"]
                super().__init__()

        self.assertEqual(Rule().build(), "h1,h2,.big,.bold,#top{margin:0;padding:0;}")

    def test_full_css_name(self):
        name = self.base.name.Name("a", "nav", ["x", "y"], attributes={"rel": "next"})
        self.assertEqual(name.build(), 'a#nav.x.y[rel="next"]')

    def test_make_selector_mixes_types_in_order(self):
        naming = self.base.name
        selector = naming.MakeSelector(
            state=":root",
            identifier="#a",
            cls=".b",
            selector=naming.AttributeSelector("data-x", '"'),
        )
        self.assertEqual(selector, ':root,#a,.b,[data-x="&#34;"]')

    def test_identifier_object_is_escaped_once(self):
        tag = self.el("div")
        tag.identifier = self.base.name.Identifier("a&b")
        self.assertEqual(tag.build(), '<div id="a&amp;b"></div>')

    def test_punctuation_is_stripped_from_tag_name(self):
        self.assertEqual(self.el("a[^]`\\").build(), "<a></a>")

    def test_empty_attribute_name_is_not_rendered(self):
        self.assertEqual(self.el("div", **{"!!": "x"}).build(), "<div></div>")

    def test_second_global_cdn_is_kept(self):
        self.base.page.require(Cdn("script", "a.js"))
        self.base.page.require(Cdn("style", "b.css"))
        html = self.base.page.new("x").build()
        self.assertIn("a.js", html)
        self.assertIn("b.css", html)
