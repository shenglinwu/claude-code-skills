"""Shared font and spacing rules for OneNote pages."""
import re

LATIN = "Aptos"
CJK_FONT = "Microsoft JhengHei"
MONO = "'Maple Mono NF CN'"
MONO_SIZE = "10pt"
BODY_SIZE = "11pt"

# Chinese/Japanese/Korean letters plus full-width punctuation.
CJK = re.compile(
    r"([⺀-⿟　-〿㐀-䶿一-鿿豈-﫿＀-￯]+)"
)

PARA_MARGIN = "margin-top:3pt;margin-bottom:3pt"
HEADING = {
    "h1": "font-size:16pt;color:#1e4e79;margin-top:18pt;margin-bottom:9pt",
    "h2": "font-size:14pt;color:#2e75b5;margin-top:18pt;margin-bottom:9pt",
    "h3": "font-size:12pt;color:#5b9bd5;margin-top:9pt;margin-bottom:6pt",
    "h4": "font-size:12pt;color:#5b9bd5;font-style:italic;margin-top:9pt;margin-bottom:6pt",
}
# OneNote shows table lines only for the border attribute. A CSS border on
# <table> or <td> is dropped and the page comes back with border:0px.
TABLE_OPEN = '<table border="1" style="border-collapse:collapse">'

# OneNote drops the style of the first run after <br />. The newline becomes a
# throwaway whitespace run that takes the loss, so the next real run (often
# code) keeps its font.
BR = "<br />\n"

HEADING_MARGIN = {
    "h1": (18, 9), "h2": (18, 9), "h3": (9, 6), "h4": (9, 6),
}


def split_cjk(text):
    """Yield (font, piece) pairs: Chinese runs get CJK_FONT, the rest LATIN."""
    for piece in CJK.split(text):
        if piece:
            yield (CJK_FONT if CJK.fullmatch(piece) else LATIN), piece
