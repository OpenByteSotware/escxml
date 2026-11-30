from dataclasses import dataclass
from typing import Optional

@dataclass(frozen=True)
class SourceLocation:
    source: str
    line: Optional[int] = None
    column: Optional[int] = None

    def to_dict(self):
        value = {"source": self.source}
        if self.line is not None:
            value["line"] = self.line
        if self.column is not None:
            value["column"] = self.column
        return value

@dataclass(frozen=True)
class Diagnostic:
    code: str
    message: str
    location: SourceLocation

    def __str__(self):
        suffix = ""
        if self.location.line is not None:
            suffix = ":%d" % self.location.line
            if self.location.column is not None:
                suffix += ":%d" % self.location.column
        return "%s%s: %s: %s" % (self.location.source, suffix, self.code, self.message)

class DiagnosticError(Exception):
    def __init__(self, diagnostics):
        self.diagnostics = tuple(diagnostics)
        super().__init__("\n".join(str(item) for item in self.diagnostics))
