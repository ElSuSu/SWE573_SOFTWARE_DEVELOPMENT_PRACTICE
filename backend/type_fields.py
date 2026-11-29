"""Starter fields and part suggestions for each product type."""
TYPE_FIELDS = {
    "Kilim": {"Pattern": ("Geometric", "Floral", "Striped"), "Edge finish": ("Fringed", "Bound")},
    "Bowl": {"Surface finish": ("Glazed", "Unglazed", "Polished"), "Shape": ("Round", "Oval")},
    "Bag": {"Closure": ("Open", "Drawstring", "Flap", "Zip"), "Carry style": ("Handheld", "Shoulder", "Crossbody")},
    "Necklace": {"Closure": ("Clasp", "Tie", "Continuous loop"), "Style": ("Single strand", "Multi-strand", "Pendant")},
    "Bath Mitt": {
        "Mitt shape": ("Five-finger", "Thumb mitt", "Fingerless", "Pouch"),
        "Cuff style": ("Plain", "Scalloped", "Drawstring"),
        "Decoration": ("Flower", "Ribbon bow"),
    },
    "Chess Set": {
        "Board construction": ("Fixed", "Foldable", "Unknown / Unverified"),
        "Board Pattern": ("Plain checkered", "Geometric border", "Floral border"),
        "Piece count": ("31 pieces", "32 pieces", "Unknown / Unverified"),
        "Piece Style": ("Figurative", "Traditional chess pieces", "Abstract"),
        "Board Finish": ("Matte", "Glossy", "Iridescent"),
    },
}

PART_SUGGESTIONS = {
    "Kilim": ("Main textile", "Border", "Fringe"),
    "Bowl": ("Body", "Foot", "Lid", "Handle"),
    "Bag": ("Body", "Strap", "Lining", "Closure", "Front panel", "Back panel", "Fringe"),
    "Necklace": ("Strand", "Pendant", "Clasp"),
    "Bath Mitt": ("Body and fingers", "Cuff", "Ribbon", "Flower decoration", "Hanging loop"),
    "Chess Set": ("Board", "Pieces", "Storage box"),
}

PART_ATTRIBUTES = {
    "Bath Mitt": {
        "Body and fingers": ("Mitt shape",),
        "Cuff": ("Cuff style",),
        "Ribbon": ("Decoration",),
        "Flower decoration": ("Decoration",),
    },
    "Chess Set": {"Board": ("Board Pattern", "Board Finish", "Board construction"), "Pieces": ("Piece Style", "Piece count")},
}

PHYSICAL_OPTIONS = {
    "colors": (
        "Black", "White", "Gray", "Brown", "Beige", "Red", "Orange", "Yellow",
        "Green", "Blue", "Purple", "Pink", "Turquoise", "Gold", "Silver", "Multicolored",
    ),
    "textures": ("Smooth", "Rough", "Ribbed", "Grainy", "Woven", "Relief", "Other / Unverified"),
    "tools": (
        "Chisel", "Mallet", "Hammer", "Carving knife", "Brush", "Needle", "Loom", "Crochet hook",
        "Potter's wheel", "Mold", "Hands", "Other / Unverified",
    ),
}

# Documentary examples in docs/craft-examples.md motivate these catalog terms.
DOCUMENTED_CHOICES = {
    "Kilim": {"material": ("Silk",), "technique": ("Slit tapestry", "Brocading")},
    "Bowl": {"material": ("Pottery",), "technique": ("Glazing", "Underglaze painting")},
    "Bag": {"material": ("Wool", "Cotton", "Copper", "Brass"), "technique": ("Slit tapestry", "Plain weaving", "Sumak", "Plaiting")},
    "Necklace": {"material": ("Gold", "Glass paste")},
    "Chess Set": {"material": ("Clay",)},
    "Bath Mitt": {
        "material": ("Yarn", "Cotton yarn", "Acrylic yarn", "Ribbon"),
        "technique": ("Crochet",),
        "process": ("Crocheting",),
    },
}
