"""Starter fields and part suggestions for each product type."""
TYPE_FIELDS = {
    "Kilim": {"Pattern": ("Geometric", "Floral", "Striped"), "Edge finish": ("Fringed", "Bound")},
    "Bowl": {"Surface finish": ("Glazed", "Unglazed", "Polished"), "Shape": ("Round", "Oval")},
    "Bag": {"Closure": ("Open", "Drawstring", "Flap", "Zip"), "Carry style": ("Handheld", "Shoulder", "Crossbody")},
    "Necklace": {"Closure": ("Clasp", "Tie", "Continuous loop"), "Style": ("Single strand", "Multi-strand", "Pendant")},
    "Chess Set": {
        "Board Pattern": ("Plain checkered", "Geometric border", "Floral border"),
        "Piece Style": ("Figurative", "Traditional chess pieces", "Abstract"),
        "Board Finish": ("Matte", "Glossy", "Iridescent"),
    },
}

PART_SUGGESTIONS = {
    "Kilim": ("Main textile", "Border", "Fringe"),
    "Bowl": ("Body", "Foot", "Lid", "Handle"),
    "Bag": ("Body", "Strap", "Lining", "Closure"),
    "Necklace": ("Strand", "Pendant", "Clasp"),
    "Chess Set": ("Board", "Pieces", "Storage box"),
}

PART_ATTRIBUTES = {
    "Chess Set": {"Board": ("Board Pattern", "Board Finish"), "Pieces": ("Piece Style",)},
}
