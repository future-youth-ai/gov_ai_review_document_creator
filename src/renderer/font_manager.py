"""Font manager - handles Chinese font registration for reportlab PDF generation."""

import os
import logging
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

logger = logging.getLogger(__name__)


class FontError(Exception):
    """Font registration error."""
    pass


class FontManager:
    """Manages font registration for PDF rendering."""

    # Built-in reportlab fonts as fallbacks
    BUILTIN_FONTS = {
        "title": "Helvetica-Bold",
        "body": "Helvetica",
        "mono": "Courier",
    }

    # Chinese font names we expect to register
    CHINESE_FONT_NAMES = {
        "title": "FangSong_GB2312",
        "body": "FangSong_GB2312",
        "heading": "SimHei",
        "title_font": "STSong",
    }

    # Font file name mappings
    FONT_FILE_MAP = {
        "FangSong_GB2312": "仿宋_GB2312.ttf",
        "SimHei": "simhei.ttf",
        "STSong": "simsun.ttc",
    }

    def __init__(self, fonts_dir: str = None):
        self.fonts_dir = fonts_dir or os.path.join(os.path.dirname(__file__), "..", "..", "fonts")
        self._registered = {}

    def register_fonts(self):
        """Register all available Chinese fonts from fonts_dir."""
        if not os.path.exists(self.fonts_dir):
            logger.warning(f"Fonts directory not found: {self.fonts_dir}, using built-in fonts")
            return

        for font_name, filename in self.FONT_FILE_MAP.items():
            font_path = os.path.join(self.fonts_dir, filename)
            if os.path.exists(font_path):
                try:
                    pdfmetrics.registerFont(TTFont(font_name, font_path))
                    self._registered[font_name] = font_path
                    logger.info(f"Registered font: {font_name}")
                except Exception as e:
                    logger.warning(f"Failed to register font {filename}: {e}")

    def get_font_name(self, role: str) -> str:
        """Get the font name for a given role (title, body, heading, etc.)."""
        desired_font = self.CHINESE_FONT_NAMES.get(role, "")
        if desired_font and desired_font in self._registered:
            return desired_font
        # Fallback to built-in
        return self.BUILTIN_FONTS.get(role, self.BUILTIN_FONTS["body"])

    def get_registered_fonts(self) -> dict:
        """Get all registered font names."""
        return dict(self._registered)
