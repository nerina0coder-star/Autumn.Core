import unittest
import warnings

from Autumn import current_base, new
from Autumn.exceptions import ContextError


class BehaviorTests(unittest.TestCase):
    def setUp(self):
        self.base = new()

        class Element(self.base.tag.Tag):
            def __init__(self, *children):
                self.name = "div"
                self.closable = True
                self.tags = list(children)
                super().__init__()

        self.el = Element

    def test_base_tag_cannot_be_instantiated(self):
        with self.assertRaises(RuntimeError):
            self.base.tag.Tag()

    def test_current_base_outside_context_raises(self):
        with self.assertRaises(ContextError):
            current_base.this()

    def test_context_is_cleared_after_exit(self):
        with self.base:
            self.assertIs(current_base.this(), self.base)
        with self.assertRaises(ContextError):
            current_base.this()

    def test_static_tag_is_cached_until_cleared(self):
        tag = self.el("old")
        self.assertEqual(tag.build(), "<div>old</div>")
        tag.tags[0] = "new"
        self.assertEqual(tag.build(), "<div>old</div>")
        tag.delete_cache()
        self.assertEqual(tag.build(), "<div>new</div>")

    def test_dynamic_tag_is_not_cached(self):
        tag = self.el("old")
        tag.dynamic = True
        tag.build()
        tag.tags[0] = "new"
        self.assertEqual(tag.build(), "<div>new</div>")

    def test_lshift_clears_cache_and_chains(self):
        tag = self.el()
        tag.build()
        self.assertIs(tag << "a" << "b", tag)
        self.assertEqual(tag.build(), "<div>ab</div>")

    def test_duplicate_identifiers_in_tree(self):
        first, second, third = self.el(), self.el(), self.el()
        first.identifier = second.identifier = third.identifier = "same"
        root = self.el(first, second, third)
        self.assertEqual(root.duplicate_identifiers(), ["same"])

    def test_script_closing_tag_injection_is_rejected(self):
        tag = self.el("</SCRIPT><b>")
        tag.name = "script"
        with self.assertRaises(ValueError):
            tag.build()

    def test_on_attribute_rejected_in_strict_mode(self):
        tag = self.el()
        tag.attributes["onClick"] = "x()"
        with self.assertRaisesRegex(ValueError, "Use of on attribute"):
            tag.build(strict=True)

    def test_production_mode_does_not_warn(self):
        tag = self.el()
        tag.attributes["onclick"] = "x()"
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            tag.build(production=True)

    def test_multiplication_creates_independent_copies(self):
        original = self.el("a")
        copies = original * 3
        copies[0].tags.append("b")
        self.assertEqual(original.tags, ["a"])
        self.assertEqual(copies[1].tags, ["a"])
        self.assertIs(copies[-1], original)

    def test_multiplication_by_non_int_raises(self):
        with self.assertRaises(TypeError):
            self.el() * 1.5

    def test_addition_order_with_list(self):
        a, b = self.el("a"), self.el("b")
        forward = a + [b]
        self.assertIs(forward[0], a)
        self.assertIs(forward[1], b)
        reverse = [b] + a
        self.assertIs(reverse[0], b)
        self.assertIs(reverse[1], a)

    def test_subtraction_removes_last_matching_child(self):
        class Other(self.el):
            pass

        first, last, keep = Other(), Other(), self.el()
        parent = self.el(first, keep, last)
        parent - Other
        self.assertEqual(len(parent.tags), 2)
        self.assertIs(parent.tags[0], first)
        self.assertIs(parent.tags[1], keep)

    def test_contains_rejects_unsupported_type(self):
        with self.assertRaises(ValueError):
            5 in self.el()

    def test_duplicate_page_name_raises(self):
        self.base.page.new("home")
        with self.assertRaises(ValueError):
            self.base.page.new("home")

    def test_duplicate_alias_raises(self):
        self.base.tag.alias("box", self.el)
        self.assertIs(self.base.tag.box, self.el)
        with self.assertRaises(ValueError):
            self.base.tag.alias("box", self.el)

    def test_invalid_identifiers_and_classes_raise(self):
        for cls in (self.base.name.Identifier, self.base.name.Class):
            for value in ("", "1abc"):
                with self.subTest(cls=cls.__name__, value=value):
                    with self.assertRaises(ValueError):
                        cls(value)

    def test_generator_values_are_unique_and_affixed(self):
        generator = self.base.name.Generator(prefix="p_", suffix="_s")
        values = [generator.generate_class() for _ in range(200)]
        self.assertEqual(len(set(values)), 200)
        self.assertTrue(all(v.startswith("p_") and v.endswith("_s") for v in values))

    def test_merge_new_combines_without_changing_sources(self):
        other = new()
        self.base.page.new("a")
        other.page.new("b")
        merged = self.base.merge_new(other)
        self.assertEqual(set(merged.page.pages), {"a", "b"})
        self.assertEqual(set(self.base.page.pages), {"a"})
        self.assertEqual(set(other.page.pages), {"b"})

    def test_closing_tag_variants_are_rejected(self):
        for name in ("script", "style"):
            for end in (" >", "\n>", "/>"):
                with self.subTest(name=name, end=end):
                    tag = self.el(f"</{name}{end}<img>")
                    tag.name = name
                    with self.assertRaises(ValueError):
                        tag.build()

    def test_style_value_cannot_escape_the_rule(self):
        class Color(self.base.style.holder):
            def __init__(self):
                self.name = "color"
                self.value = "red;} body{display:none"
                super().__init__()

        try:
            out = Color().build()
        except ValueError:
            return
        self.assertNotIn("}", out)

    def test_plain_tag_passes_strict_mode(self):
        self.assertEqual(self.el().build(strict=True), "<div></div>")

    def test_adding_int_raises(self):
        with self.assertRaises(TypeError):
            self.el() + 5

