"""
The cfile package
"""

from cfile.factory import CFactory
from cfile.writer import Writer
from cfile.style import (
    StyleOptions,
    BraceWrapping,
    BreakBeforeBraces,
    Alignment,
    CStd,
    PPDirectiveIndent,
    ShortFunction,
)

__version__ = "0.5.4"

__all__ = ["__version__",
           "CFactory",
           "Writer",
           "StyleOptions",
           "BraceWrapping",
           "BreakBeforeBraces",
           "Alignment",
           "CStd",
           "PPDirectiveIndent",
           "ShortFunction",
           ]
