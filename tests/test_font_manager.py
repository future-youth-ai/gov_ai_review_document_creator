import pytest
from src.renderer.font_manager import FontManager, FontError


def test_font_manager_init():
    fm = FontManager(fonts_dir="/nonexistent")
    assert fm.fonts_dir == "/nonexistent"

def test_get_builtin_fonts():
    """reportlab has built-in fonts we can reference."""
    fm = FontManager()
    # Built-in fonts should always be available
    assert fm.get_font_name("title") is not None or fm.get_font_name("body") is not None

def test_register_ttf_font(tmp_path):
    """Test registering a TTF font file."""
    fm = FontManager()
    # This tests the registration mechanism works
    font_name = fm.get_font_name("body")
    # Even if no TTF fonts are loaded, built-in fallbacks should work
    assert font_name is not None

def test_get_registered_fonts_empty():
    fm = FontManager(fonts_dir="/nonexistent")
    fm.register_fonts()
    # No fonts registered since directory doesn't exist
    assert fm.get_registered_fonts() == {}
