"""Content parser - converts Markdown to structured blocks for PDF rendering."""

import re
from dataclasses import dataclass


@dataclass
class Block:
    """A single content block."""
    type: str           # heading | paragraph | list | table
    text: str = ""
    level: int = 0      # For headings (1-6)
    headers: list = None  # For tables
    rows: list = None   # For tables
    items: list = None  # For lists


class ContentParser:
    """Parses Markdown into structured blocks for PDF rendering."""

    def parse(self, markdown_text: str) -> list[Block]:
        """Parse Markdown text into a list of Blocks."""
        blocks = []
        lines = markdown_text.strip().split("\n")
        i = 0

        while i < len(lines):
            line = lines[i]

            # Heading
            heading_match = re.match(r"^(#{1,6})\s+(.+)$", line)
            if heading_match:
                blocks.append(Block(
                    type="heading",
                    text=heading_match.group(2).strip(),
                    level=len(heading_match.group(1)),
                ))
                i += 1
                continue

            # Table
            if "|" in line and i + 1 < len(lines) and "|---" in lines[i + 1]:
                table, i = self._parse_table(lines, i)
                blocks.append(table)
                continue

            # List
            if re.match(r"^\s*[-*]\s+", line):
                list_items, i = self._parse_list(lines, i)
                blocks.append(Block(type="list", items=list_items))
                continue

            # Paragraph (collect consecutive non-empty lines)
            if line.strip():
                paragraph_lines = []
                while i < len(lines) and lines[i].strip() and not re.match(r"^(#{1,6})\s+", lines[i]) and not re.match(r"^\s*[-*]\s+", lines[i]) and "|" not in lines[i]:
                    paragraph_lines.append(lines[i].strip())
                    i += 1
                if paragraph_lines:
                    blocks.append(Block(
                        type="paragraph",
                        text=" ".join(paragraph_lines),
                    ))
                continue

            i += 1

        return blocks

    def _parse_table(self, lines: list, start: int) -> tuple:
        """Parse a Markdown table starting at the given line."""
        i = start
        # Header row
        header_line = lines[i].strip()
        headers = [h.strip() for h in header_line.strip("|").split("|")]
        i += 1
        # Skip separator
        i += 1
        # Data rows
        rows = []
        while i < len(lines) and "|" in lines[i] and lines[i].strip():
            row = [c.strip() for c in lines[i].strip("|").split("|")]
            rows.append(row)
            i += 1
        return Block(type="table", headers=headers, rows=rows), i

    def _parse_list(self, lines: list, start: int) -> tuple:
        """Parse a Markdown list starting at the given line."""
        items = []
        i = start
        while i < len(lines):
            match = re.match(r"^\s*[-*]\s+(.+)$", lines[i])
            if match:
                items.append(match.group(1).strip())
                i += 1
            else:
                break
        return items, i
