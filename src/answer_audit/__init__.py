"""Audit physics answers, reference solutions and derivations instead of string-matching them."""
from .derivation import audit_derivation
from .equivalence import compare
from .items import Item, grade, load_items
from .parsing import ParseError, parse
from .reference import audit_reference

__version__ = "0.1.0"
__all__ = ["Item", "ParseError", "audit_derivation", "audit_reference", "compare",
           "grade", "load_items", "parse"]
