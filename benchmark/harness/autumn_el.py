"""Generic Autumn tag."""
from Autumn import new

Base = new()


class El(Base.tag.Tag):
    """Generic Autumn tag, so each element doesn't need its own class."""

    def __init__(self, name, *children, cls=None, id=None, attrs=None,
                 closable=True, dynamic=True):
        self.name = name
        self.closable = closable
        self.tags = list(children)
        self.classes = [cls] if cls else []
        self.identifier = id
        self.attributes = attrs or {}
        self.dynamic = dynamic  # True bypasses Autumn's build cache
        super().__init__()


def S(name, *children, **kw):
    """Static tag: built once, then cached."""
    return El(name, *children, dynamic=False, **kw)
