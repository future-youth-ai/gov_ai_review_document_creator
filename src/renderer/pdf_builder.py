"""PDF builder - uses reportlab to generate bid document PDFs."""

import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm, cm
from reportlab.lib.colors import HexColor, black, white
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    ListFlowable, ListItem, PageBreak, KeepTogether
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.platypus.flowables import HRFlowable

from src.renderer.font_manager import FontManager


class PDFBuilder:
    """Generates PDF bid documents using reportlab."""

    PAGE_WIDTH, PAGE_HEIGHT = A4
    LEFT_MARGIN = 2.5 * cm
    RIGHT_MARGIN = 2.5 * cm
    TOP_MARGIN = 3.0 * cm
    BOTTOM_MARGIN = 2.5 * cm

    def __init__(self):
        self.font_manager = FontManager()
        self.font_manager.register_fonts()
        self.styles = self._create_styles()

    def _create_styles(self) -> dict:
        """Create paragraph styles for different content types."""
        styles = {}
        body_font = self.font_manager.get_font_name("body")
        heading_font = self.font_manager.get_font_name("heading")
        title_font = self.font_manager.get_font_name("title_font")

        # Document title style
        styles["Title"] = ParagraphStyle(
            "DocTitle",
            fontName=heading_font,
            fontSize=18,
            leading=24,
            alignment=TA_CENTER,
            spaceAfter=6,
            textColor=black,
        )

        # Heading 1
        styles["H1"] = ParagraphStyle(
            "Heading1",
            fontName=heading_font,
            fontSize=16,
            leading=20,
            alignment=TA_CENTER,
            spaceBefore=12,
            spaceAfter=6,
            textColor=HexColor("#000000"),
        )

        # Heading 2
        styles["H2"] = ParagraphStyle(
            "Heading2",
            fontName=heading_font,
            fontSize=14,
            leading=18,
            alignment=TA_LEFT,
            spaceBefore=10,
            spaceAfter=4,
        )

        # Heading 3
        styles["H3"] = ParagraphStyle(
            "Heading3",
            fontName=heading_font,
            fontSize=12,
            leading=16,
            alignment=TA_LEFT,
            spaceBefore=8,
            spaceAfter=4,
        )

        # Body paragraph
        styles["Body"] = ParagraphStyle(
            "BodyText",
            fontName=body_font,
            fontSize=10.5,
            leading=16,
            alignment=TA_JUSTIFY,
            spaceBefore=2,
            spaceAfter=4,
            firstLineIndent=21,
        )

        return styles

    def build(self, blocks: list, output_path: str, header_text: str = None):
        """Build a PDF from a list of content blocks."""
        dir_path = os.path.dirname(output_path)
        if dir_path:
            os.makedirs(dir_path, exist_ok=True)

        doc = SimpleDocTemplate(
            output_path,
            pagesize=A4,
            leftMargin=self.LEFT_MARGIN,
            rightMargin=self.RIGHT_MARGIN,
            topMargin=self.TOP_MARGIN,
            bottomMargin=self.BOTTOM_MARGIN,
        )

        story = self._blocks_to_story(blocks)

        if header_text:
            def add_header(canvas, doc_instance):
                canvas.saveState()
                canvas.setFont(self.font_manager.get_font_name("body"), 8)
                canvas.drawCentredString(
                    self.PAGE_WIDTH / 2,
                    self.PAGE_HEIGHT - 1.5 * cm,
                    header_text
                )
                canvas.restoreState()
            doc.build(story, onFirstPage=add_header, onLaterPages=add_header)
        else:
            doc.build(story)

    def _blocks_to_story(self, blocks: list) -> list:
        """Convert content blocks to reportlab story elements."""
        story = []

        for block in blocks:
            if block.type == "heading":
                story.extend(self._heading_to_story(block))
            elif block.type == "paragraph":
                story.extend(self._paragraph_to_story(block))
            elif block.type == "list":
                story.extend(self._list_to_story(block))
            elif block.type == "table":
                story.extend(self._table_to_story(block))
            story.append(Spacer(1, 4))

        return story

    def _heading_to_story(self, block) -> list:
        style_key = f"H{block.level}"
        if style_key in self.styles:
            return [Paragraph(block.text, self.styles[style_key])]
        return [Paragraph(block.text, self.styles["H2"])]

    def _paragraph_to_story(self, block) -> list:
        return [Paragraph(block.text, self.styles["Body"])]

    def _list_to_story(self, block) -> list:
        items = []
        for item_text in block.items:
            items.append(ListItem(Paragraph(item_text, self.styles["Body"])))

        list_flowable = ListFlowable(
            items,
            bulletType="bullet",
            bulletFontName=self.font_manager.get_font_name("body"),
            bulletFontSize=8,
            bulletOffsetX=0,
            bulletOffsetY=3,
            leftIndent=20,
        )
        return [list_flowable]

    def _table_to_story(self, block) -> list:
        if not block.rows:
            return []

        data = [block.headers] + block.rows
        col_count = len(block.headers)

        for i, row in enumerate(data):
            while len(row) < col_count:
                row.append("")

        table = Table(data, colWidths=None, repeatRows=1)

        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), HexColor("#D9D9D9")),
            ("TEXTCOLOR", (0, 0), (-1, 0), black),
            ("FONTNAME", (0, 0), (-1, 0), self.font_manager.get_font_name("heading")),
            ("FONTSIZE", (0, 0), (-1, 0), 10),
            ("FONTSIZE", (0, 1), (-1, -1), 9),
            ("ALIGN", (0, 0), (-1, -1), "LEFT"),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("GRID", (0, 0), (-1, -1), 0.5, black),
            ("BACKGROUND", (0, 1), (-1, -1), white),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [white, HexColor("#F5F5F5")]),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ]))

        return [table]
