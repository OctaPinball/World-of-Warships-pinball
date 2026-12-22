"""Collects warnings/errors grouped by category and writes a readable report."""

from collections import OrderedDict


class Report:
    def __init__(self):
        self.errors = OrderedDict()     # category -> [message]
        self.warnings = OrderedDict()
        self.notes = OrderedDict()      # informational, nothing to fix
        self.stats = OrderedDict()

    def _add(self, store, category, message):
        store.setdefault(category, []).append(message)

    def error(self, category, message):
        self._add(self.errors, category, message)

    def warn(self, category, message):
        self._add(self.warnings, category, message)

    def note(self, category, message):
        self._add(self.notes, category, message)

    def count(self, key, n=1):
        self.stats[key] = self.stats.get(key, 0) + n

    def as_dict(self):
        return {"errors": self.errors, "warnings": self.warnings,
                "notes": self.notes, "stats": self.stats}

    def text(self) -> str:
        lines = ["MPF yaml -> design scene export report", "=" * 40, ""]
        lines.append("Stats:")
        for key, value in self.stats.items():
            lines.append("  %-40s %s" % (key, value))
        for title, store in (("ERRORS", self.errors), ("WARNINGS", self.warnings), ("NOTES", self.notes)):
            total = sum(len(v) for v in store.values())
            lines += ["", "%s (%d)" % (title, total), "-" * 40]
            for category, messages in store.items():
                lines.append("[%s] %d" % (category, len(messages)))
                for message in messages:
                    lines.append("    " + message)
        return "\n".join(lines) + "\n"
