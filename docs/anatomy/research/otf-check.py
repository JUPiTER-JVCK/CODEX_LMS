"""Generate and validate the original CFF-flavoured OpenType font."""

from font_fixture import check_outlines, map_sfnt


if __name__ == "__main__":
    sample = map_sfnt("sample.otf", "otf", cff=True)
    check_outlines(sample)
    sample.finish(__file__)
