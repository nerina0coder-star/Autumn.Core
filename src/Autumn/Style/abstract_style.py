import threading

from Autumn.Naming import Class, Identifier
from Autumn.Style.Styles import StyleHolder
from Autumn.abstract_base import AbstractBase
from Autumn.decorators import no_lock

class AbstractStyle(AbstractBase):
    """
    The base style class that build styles like:

    class-name {
        color: red;
    }

    Note on self.name: This is the tag name we apply the styles on,
    to also apply it on its identifier and classes, set self.identifier to its identifier
    and self.classes to its classes.
    """

    __no_new__ = True

    def __init__(self):

        if getattr(self, "name", None) is None:
            self.name = []
        if getattr(self, "identifier", None) is None:
            self.identifier = []
        if getattr(self, "classes", None) is None:
            self.classes = []
        if not (hasattr(self, "styles") and isinstance(self.styles, list)):
            self.styles = []
        if not (hasattr(self, "dynamic") and isinstance(self.dynamic, bool)):
            self.dynamic = False
        if not (hasattr(self, "_cache") and isinstance(self._cache, list)):
            self._cache = []

        if not hasattr(self, "worth"):
            self.worth = 0

        if not isinstance(self.name, list):
            self.name = [self.name]  # type: Ignore

        self._lock = threading.RLock()

        # Please note that this is because user's code is unpredictable, therefore using RLock's flexibility
        # is REQUIRED. Even I consider RLock a code smell, but in this case, it cannot be helped.

    def build(self, cache_if_possible=True, **kwargs):
        """
        Builds the style.
        :param cache_if_possible: If true, the style is cached if this style is not dynamic.
        :param kwargs: The kwargs to pass to all sub-style holders.
        :return:
        """  # TODO add at rules support
        if not self.dynamic and self._cache:
            return self._cache[-1]

        if (result := self.before_build(**kwargs)) is not None:
            if not self._cache and not self.dynamic and cache_if_possible:
                self._cache.append(result)
            return result

        out: list[str] = []
        name_ran: bool = False
        class_ran: bool = False

        if self.name:
            for name in self.name[0:-1]:
                out.extend(
                    [name.build(**kwargs) if not isinstance(name, str) else name, ","]
                )
            out.append(
                self.name[-1]
                if isinstance(self.name[-1], str)
                else self.name[-1].build(**kwargs)
            )
            name_ran = True
        if self.classes:
            if name_ran:
                out.append(",")
            for cls in self.classes[0:-1]:
                if isinstance(cls, str):
                    cls = Class(cls)
                out.extend([f".{cls}", ","])
            cls = self.classes[-1]
            if isinstance(cls, str):
                cls = Class(cls)
            out.append(f".{cls}")
            class_ran = True
        if self.identifier:
            if name_ran or class_ran:
                out.append(",")
            for identifier in self.identifier[0:-1]:
                if isinstance(identifier, str):
                    identifier = Identifier(identifier)
                out.extend([f"#{str(identifier)}", ","])
            identifier = self.identifier[-1]
            if isinstance(identifier, str):
                identifier = Identifier(identifier)
            out.append(f"#{identifier}")

        out.append("{")

        if self.styles:
            for style in self.styles:
                out.append(
                    style.build(**kwargs) if isinstance(style, StyleHolder) else style
                )

        out.append("}")

        out: str = "".join(out)

        if not self._cache and not self.dynamic and cache_if_possible:
            self._cache.append(out)

        return "".join(out)

    def __eq__(self, other):
        return int(self.worth) == int(other.worth)

    @no_lock
    def __ne__(self, other):
        return not self == other

    def __lt__(self, other):
        return int(self.worth) < int(other.worth)
