"""Template selector - randomly selects templates by type."""

import random
from src.pattern_lib.loader import PatternLoader


class TemplateSelector:
    """Selects templates from the pattern library."""

    def __init__(self, loader: PatternLoader):
        self.loader = loader
        self._cache: dict[str, list[dict]] = {}

    def select(self, doc_type: str) -> dict:
        """Randomly select a template for the given document type."""
        if doc_type not in self._cache:
            self._cache[doc_type] = self.loader.load_by_type(doc_type)

        templates = self._cache[doc_type]
        if not templates:
            raise ValueError(f"No templates found for type: {doc_type}")

        return random.choice(templates)

    def refresh(self):
        """Clear cache and reload templates."""
        self._cache.clear()
