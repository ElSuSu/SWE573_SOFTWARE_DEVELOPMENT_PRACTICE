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


# Product types remain stable. Families group the picker and aliases aid discovery.
TYPE_NAV = {
    "Kilim": ("Textiles", "Kilim", ("halı", "rug")),
    "Bowl": ("Tableware", "Kase", ("çanak",)),
    "Bag": ("Accessories", "Çanta", ("heybe",)),
    "Necklace": ("Accessories", "Kolye", ()),
    "Chess Set": ("Games", "Satranç Takımı", ("satranç",)),
    "Bath Mitt": ("Personal care", "Eldiven Lif", ("lif", "banyo lifi")),
    "Decorative Object": ("Decor", "Dekoratif Obje", ("obje",)),
    "Sculpture": ("Decor", "Heykel", ("heykelcik",)),
    "Decorative Plaque": ("Decor", "Dekoratif Pano", ("pano",)),
    "Plate": ("Tableware", "Tabak", ("çini tabak", "dekoratif tabak")),
    "Drinkware Set": ("Tableware", "İçecek Takımı", ("içecek seti",)),
    "Cosmetic Object": ("Personal care", "Kozmetik Objesi", ("kozmetik",)),
    "Other Craft": ("Other", "Diğer El İşi", ()),
}

TYPE_FIELDS.update({
    "Decorative Object": {
        "Subtype": ("Pomegranate ornament", "Other ornament"),
        "Motif": ("Spiral", "Floral", "Dots"),
        "Surface appearance": ("Glossy", "Matte", "Raised decoration"),
    },
    "Sculpture": {
        "Subtype": ("Bust", "Figurine", "Other sculpture"),
        "Subject": ("Human figure", "Bird", "Human with birds", "Human holding a basket"),
        "Surface appearance": ("Metallic-looking", "Glossy", "Matte"),
    },
    "Decorative Plaque": {
        "Subtype": ("String art plaque", "Other plaque"),
        "Motif": ("Crescent and star", "Geometric", "Floral"),
        "Mounting": ("Display stand", "Wall hanging", "Unknown / Unverified"),
    },
    "Plate": {
        "Subtype": ("Decorative plate", "Serving plate", "Other plate"),
        "Motif": ("Floral", "Radial rosette", "Geometric"),
        "Rim profile": ("Scalloped", "Plain"),
    },
    "Drinkware Set": {
        "Subtype": ("Turkish coffee cup set", "Tea set", "Other drinkware set"),
        "Decoration": ("Openwork", "Relief", "Floral"),
        "Surface appearance": ("Silver-colored", "Glossy", "Matte"),
    },
    "Cosmetic Object": {
        "Subtype": ("Wet-activated lip color", "Other cosmetic object"),
        "Activation": ("Moisten with water", "Ready to apply", "Unknown / Unverified"),
        "Lid shape": ("Conical", "Flat"),
        "Decoration": ("Painted bands", "Painted motifs", "Plain"),
    },
    "Other Craft": {"Subtype": ("Unclassified object",)},
})

PART_SUGGESTIONS.update({
    "Decorative Object": ("Body", "Crown", "Decorative band", "Base"),
    "Sculpture": ("Main figure", "Bird figures", "Headwear", "Clothing", "Basket", "Base"),
    "Decorative Plaque": ("Wood backing", "Thread motif", "Nail outline", "Display stand"),
    "Plate": ("Center", "Border", "Rim", "Back"),
    "Drinkware Set": ("Cup insert", "Cup holder", "Lid", "Saucer", "Handle"),
    "Cosmetic Object": ("Color dish", "Conical lid", "Applicator"),
    "Other Craft": ("Body", "Base", "Lid", "Handle", "Decoration"),
})

PART_ATTRIBUTES.update({
    "Decorative Object": {"Body": ("Motif", "Surface appearance"), "Crown": ("Surface appearance",),
                          "Decorative band": ("Motif", "Surface appearance")},
    "Sculpture": {part: ("Subject", "Surface appearance") for part in PART_SUGGESTIONS["Sculpture"]},
    "Decorative Plaque": {"Thread motif": ("Motif",), "Display stand": ("Mounting",)},
    "Plate": {"Center": ("Motif",), "Border": ("Motif",), "Rim": ("Rim profile",)},
    "Drinkware Set": {part: ("Decoration", "Surface appearance") for part in PART_SUGGESTIONS["Drinkware Set"]},
    "Cosmetic Object": {"Color dish": ("Activation",), "Conical lid": ("Lid shape", "Decoration"),
                        "Applicator": ("Activation",)},
})

DOCUMENTED_CHOICES.update({
    "Decorative Object": {"material": ("Ceramic", "Clay"), "technique": ("Painting", "Glazing", "Relief decoration")},
    "Sculpture": {"material": ("Ceramic", "Clay", "Metal", "Wood", "Plaster", "Resin"),
                  "technique": ("Modeling", "Casting", "Carving", "Painting", "Glazing")},
    "Decorative Plaque": {"material": ("Wood", "Thread", "Metal nails"), "technique": ("String art", "Assembly")},
    "Plate": {"material": ("Ceramic", "Clay"), "technique": ("Painting", "Glazing", "Underglaze painting")},
    "Drinkware Set": {"material": ("Ceramic", "Porcelain", "Metal", "Silver"),
                      "technique": ("Openwork", "Embossing", "Casting", "Glazing")},
    "Cosmetic Object": {"material": ("Ceramic", "Clay", "Pigment"),
                        "technique": ("Modeling", "Painting", "Glazing")},
})
