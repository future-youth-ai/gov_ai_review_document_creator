"""Pattern library loader - loads YAML templates."""

import os
import glob
import yaml


class PatternError(Exception):
    """Pattern loading error."""
    pass


class PatternLoader:
    """Loads YAML templates from the patterns directory."""

    def __init__(self, patterns_dir: str):
        self.patterns_dir = patterns_dir

    def load_all(self) -> list[dict]:
        """Load all templates from all subdirectories."""
        if not os.path.exists(self.patterns_dir):
            raise PatternError(f"Patterns directory not found: {self.patterns_dir}")

        templates = []
        for type_dir in sorted(os.listdir(self.patterns_dir)):
            dir_path = os.path.join(self.patterns_dir, type_dir)
            if not os.path.isdir(dir_path):
                continue
            for file_path in sorted(glob.glob(os.path.join(dir_path, "*.yaml"))):
                template = self._load_file(file_path)
                templates.append(template)
        return templates

    def load_by_type(self, doc_type: str) -> list[dict]:
        """Load templates for a specific document type."""
        type_dir = os.path.join(self.patterns_dir, doc_type)
        if not os.path.exists(type_dir):
            raise PatternError(f"Pattern type directory not found: {type_dir}")

        templates = []
        for file_path in sorted(glob.glob(os.path.join(type_dir, "*.yaml"))):
            template = self._load_file(file_path)
            templates.append(template)
        return templates

    def _load_file(self, file_path: str) -> dict:
        """Load and validate a single YAML template."""
        with open(file_path, "r", encoding="utf-8") as f:
            template = yaml.safe_load(f)

        self._validate(template, file_path)
        return template

    def _validate(self, template: dict, file_path: str):
        """Validate template structure."""
        required = ["doc_type", "template_id", "sections", "quality_markers"]
        for field_name in required:
            if field_name not in template:
                raise PatternError(
                    f"Template {file_path} missing required field: {field_name}"
                )
        for section in template["sections"]:
            for section_field in ["name", "structure", "format_style"]:
                if section_field not in section:
                    raise PatternError(
                        f"Section in {file_path} missing required field: {section_field}"
                    )
