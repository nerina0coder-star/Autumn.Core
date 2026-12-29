import unittest

from markupsafe import Markup

from Autumn import new
from Autumn.Tag.Meta import Cdn


def make(base, tag_name, *children, **attrs):
    class T(base.tag.Tag):
        def __init__(self):
            self.name = tag_name
            self.closable = True
            self.tags = list(children)
            self.attributes = dict(attrs)
            super().__init__()
    return T()


class AutumnTests(unittest.TestCase):
    def setUp(self):
        self.base = new()

    def test_nesting(self):
        base = self.base
        tree = make(base, "div", make(base, "div", make(base, "p", "x")))
        self.assertEqual(tree.build(), "<div><div><p>x</p></div></div>")


    def test_text_is_escaped(self):
        base = self.base
        self.assertEqual(make(base, "p", "<b>").build(), "<p>&lt;b&gt;</p>")
        self.assertEqual(make(base, "p", Markup("<b>hi</b>")).build(), "<p><b>hi</b></p>")


    def test_class_and_id_are_escaped(self):
        base = self.base
        tag = make(base, "p")
        tag.classes = ['a"><i>']
        tag.identifier = 'b"><i>'
        self.assertNotIn("<i>", tag.build())


    def test_attributes(self):
        base = self.base
        self.assertEqual(make(base, "p", tabindex=1, hidden=False).build(), '<p tabindex="1"></p>')


    def test_multiply(self):
        base = self.base
        copies = make(base, "p", "a") * 3
        self.assertEqual([t.build() for t in copies], ["<p>a</p>"] * 3)
        self.assertEqual(make(base, "p") * 0, [])


    def test_global_cdn(self):
        base = self.base
        base.page.require(Cdn("script", "a.js"))
        html = base.page.new("home").build()
        self.assertIn('<script src="a.js" type="application/javascript">', html)


    def test_quoted_css_value(self):
        base = self.base
        class Content(base.style.holder):
            def __init__(self):
                self.name = "content"
                self.value = '"hello"'
                super().__init__()
        self.assertEqual(Content().build(), 'content:"hello";')


    def test_string_style_name(self):
        base = self.base
        class Red(base.style.Style):
            def __init__(self):
                self.name = "p"
                self.styles = ["color:red;"]
                super().__init__()
        base.style.register("red", Red())
        self.assertEqual(base.style.build("red"), "p{color:red;}")


    def test_selectors(self):
        base = self.base
        self.assertEqual(base.name.AttributeSelector("type", "text").build(), '[type="text"]')
        self.assertEqual(base.name.MakeSelector(cls=[".a", ".b"]), ".a,.b")


    def test_register_tag(self):
        base = self.base
        class Foo:
            pass
        base.tag.tag(Foo)
        self.assertIs(base.tag.find("Foo"), Foo)


    def test_with_returns_base(self):
        base = self.base
        base = new()
        with base as current:
            self.assertIs(current, base)