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


# Broad families keep form choices navigable as the object vocabulary grows.
_FAMILY_TYPES = {
    "Textile Arts": {
        "Rug / Carpet": "Halı", "Tapestry": "Duvar Dokuması", "Quilt": "Yorgan",
        "Blanket": "Battaniye", "Embroidery": "Nakış", "Scarf": "Atkı",
        "Shawl": "Şal", "Garment": "Giysi", "Hat": "Şapka",
    },
    "Pottery and Tableware": {
        "Vase": "Vazo", "Jar": "Kavanoz", "Pitcher": "Sürahi", "Cup": "Fincan",
        "Teapot": "Çaydanlık", "Cooking Pot": "Tencere", "Tile": "Çini Karo", "Tray": "Tepsi",
    },
    "Basketry and Containers": {"Basket": "Sepet", "Box": "Kutu", "Storage Chest": "Sandık", "Mat": "Hasır"},
    "Jewelry": {"Ring": "Yüzük", "Bracelet": "Bilezik", "Earrings": "Küpe", "Brooch": "Broş"},
    "Music and Performance": {"Drum": "Davul", "Flute": "Flüt", "Lute": "Lavta", "Mask": "Maske", "Puppet": "Kukla"},
    "Tools and Household": {"Spoon": "Kaşık", "Lamp": "Lamba", "Stool": "Tabure", "Fishing Harpoon": "Balıkçı Zıpkını"},
    "Decor": {"Mirror": "Ayna", "Frame": "Çerçeve", "Ritual Object": "Ritüel Objesi"},
    "Games": {"Toy": "Oyuncak"},
}
for family, entries in _FAMILY_TYPES.items():
    TYPE_NAV.update({name: (family, turkish, ()) for name, turkish in entries.items()})
for name, family in {
    "Kilim": "Textile Arts", "Bowl": "Pottery and Tableware", "Plate": "Pottery and Tableware",
    "Drinkware Set": "Pottery and Tableware", "Necklace": "Jewelry",
}.items():
    _, turkish, aliases = TYPE_NAV[name]
    TYPE_NAV[name] = (family, turkish, tuple(alias for alias in aliases if alias not in ("halı", "rug")))
TYPE_NAV["Rug / Carpet"] = ("Textile Arts", "Halı", ("rug", "carpet"))

TYPE_FIELDS["Rug / Carpet"] = {
    "Construction": ("Handwoven", "Machine woven", "Unknown / Unverified"),
    "Pile structure": ("Knotted pile", "Flatweave", "Loop pile", "Unknown / Unverified"),
    "Knot type": ("Symmetrical knot", "Asymmetrical knot", "Unknown / Unverified"),
    "Motif": ("Medallion", "Floral", "Geometric", "Striped"),
    "Edge finish": ("Fringed", "Bound", "Braided", "Plain"),
}
PART_SUGGESTIONS["Rug / Carpet"] = ("Main field", "Border", "Fringe", "Backing")
PART_ATTRIBUTES["Rug / Carpet"] = {
    "Main field": ("Construction", "Pile structure", "Knot type", "Motif"),
    "Border": ("Motif", "Edge finish"), "Fringe": ("Edge finish",),
}
DOCUMENTED_CHOICES["Rug / Carpet"] = {
    "material": ("Wool", "Cotton", "Silk", "Synthetic fiber"),
    "technique": ("Weaving", "Hand knotting", "Machine weaving", "Tufting"),
}
for name in ("Basket", "Vase", "Jar", "Pitcher", "Teapot", "Box", "Storage Chest"):
    PART_SUGGESTIONS[name] = ("Body", "Base", "Rim", "Handle", "Lid")

_FAMILY_STARTERS = {
    "Textile Arts": (("Wool", "Cotton", "Silk", "Yarn"), ("Weaving", "Embroidery", "Sewing")),
    "Pottery and Tableware": (("Clay", "Ceramic", "Porcelain"), ("Modeling", "Glazing", "Painting")),
    "Basketry and Containers": (("Reed", "Willow", "Straw", "Wood"), ("Basket weaving", "Plaiting", "Assembly")),
    "Jewelry": (("Gold", "Silver", "Glass beads", "Metal"), ("Casting", "Beading", "Assembly")),
    "Music and Performance": (("Wood", "Leather", "Textile", "Metal"), ("Carving", "Sewing", "Assembly")),
    "Tools and Household": (("Wood", "Metal", "Stone", "Ceramic"), ("Carving", "Casting", "Assembly")),
    "Decor": (("Wood", "Metal", "Glass", "Textile"), ("Carving", "Painting", "Assembly")),
    "Games": (("Wood", "Clay", "Textile"), ("Carving", "Modeling", "Painting")),
}
for family, entries in _FAMILY_TYPES.items():
    materials, techniques = _FAMILY_STARTERS[family]
    for name in entries:
        DOCUMENTED_CHOICES.setdefault(name, {"material": materials, "technique": techniques})


HOME_TEXTILE_TYPES = {
    "Curtain": "Perde", "Blanket": "Battaniye", "Sofa Cover": "Koltuk Kılıfı",
    "Cushion": "Minder", "Prayer Rug": "Seccade", "Other Home Textile": "Diğer Ev Tekstili",
}
for name, label in HOME_TEXTILE_TYPES.items():
    if name not in TYPE_NAV:
        TYPE_NAV[name] = ("Textile Arts", label, ())
    DOCUMENTED_CHOICES.setdefault(name, DOCUMENTED_CHOICES["Blanket"])
    PART_SUGGESTIONS.setdefault(name, ("Main textile", "Border", "Backing", "Decoration"))

HOME_LIVING_GROUPS = {
    **{name: "Home Textiles" for name in HOME_TEXTILE_TYPES},
    **{name: "Kitchenware" for name in ("Bowl", "Plate", "Cup", "Teapot", "Tray", "Cooking Pot", "Pitcher", "Drinkware Set")},
    **{name: "Decor" for name in ("Decorative Object", "Decorative Plaque", "Sculpture", "Vase", "Mirror", "Frame")},
    "Bath Mitt": "Bath", "Lamp": "Lighting", "Stool": "Furniture",
    "Basket": "Organization", "Box": "Organization", "Storage Chest": "Organization",
}
TYPE_FIELDS["Curtain"] = {
    "Subtype": ("Sheer curtain", "Drapery panel", "Roller blind", "Curtain accessory", "Mosquito net", "Other curtain"),
    "Mounting": ("Rings", "Curtain track", "Rod pocket", "Roller mechanism", "Unknown / Unverified"),
    "Pattern": ("Floral", "Striped", "Solid", "Checked", "Geometric", "Polka dot", "Unknown / Unverified"),
}
DOCUMENTED_CHOICES["Curtain"] = {
    "material": ("Wood", "Lace", "Jute", "Velvet", "Linen", "Metal", "Cotton", "Polyester", "Satin", "Suede", "Textile", "Silk"),
    "technique": ("Weaving", "Sewing", "Embroidery", "Printing"),
}
PART_SUGGESTIONS["Curtain"] = ("Main panel", "Lining", "Heading", "Hem", "Rings", "Rod", "Tieback", "Roller mechanism")
PART_ATTRIBUTES["Curtain"] = {
    part: ("Mounting",) if part in ("Heading", "Rings", "Rod", "Roller mechanism") else ("Pattern",)
    for part in PART_SUGGESTIONS["Curtain"]
}

for name, label, group, materials, techniques in (
    ("Door", "Kapı", "Building and Hardware", ("Wood", "Metal"), ("Carving", "Assembly")),
    ("Planter", "Saksı", "Plants and Growing", ("Clay", "Ceramic"), ("Modeling", "Glazing")),
    ("Apron", "Önlük", "Kitchen Textiles", ("Cotton", "Linen"), ("Sewing", "Weaving")),
    ("Broom", "Süpürge", "Cleaning", ("Straw", "Wood"), ("Binding", "Assembly")),
    ("Garden Tool", "Bahçe Aleti", "Garden", ("Wood", "Metal"), ("Carving", "Forging")),
    ("Electrical Appliance", "Elektrikli Alet", "Electrical Appliances", ("Metal", "Plastic"), ("Assembly",)),
):
    TYPE_NAV[name] = ("Home and Living", label, ())
    HOME_LIVING_GROUPS[name] = group
    DOCUMENTED_CHOICES[name] = {"material": materials, "technique": techniques}


# Object-specific prompts complement family vocabulary and the common physical fields.
_TYPE_DETAIL = {
    "Tapestry": ("Display method", ("Wall hanging", "Framed", "Unverified"), ("Woven field", "Border", "Hanging sleeve")),
    "Quilt": ("Quilt structure", ("Patchwork", "Wholecloth", "Appliqué", "Unverified"), ("Top", "Batting", "Backing", "Binding")),
    "Blanket": ("Structure", ("Woven", "Knitted", "Crocheted", "Unverified"), ("Main textile", "Edge binding", "Fringe")),
    "Embroidery": ("Support", ("Fabric panel", "Garment", "Framed textile", "Unverified"), ("Ground fabric", "Stitched motif", "Border")),
    "Scarf": ("End finish", ("Fringed", "Hemmed", "Unverified"), ("Main textile", "Ends", "Fringe")),
    "Shawl": ("Shape", ("Rectangular", "Square", "Triangular", "Unverified"), ("Main textile", "Border", "Fringe")),
    "Garment": ("Closure", ("Buttons", "Tie", "Pullover", "Unverified"), ("Body", "Sleeves", "Collar", "Closure")),
    "Hat": ("Brim", ("Full brim", "Visor", "Brimless", "Unverified"), ("Crown", "Brim", "Band", "Lining")),
    "Sofa Cover": ("Fit", ("Fitted", "Loose throw", "Unverified"), ("Seat panel", "Arm panels", "Back panel", "Fasteners")),
    "Cushion": ("Closure", ("Zip", "Envelope", "Buttons", "Stitched", "Unverified"), ("Front", "Back", "Filling", "Closure")),
    "Prayer Rug": ("Main motif", ("Arch", "Medallion", "Geometric", "Unverified"), ("Field", "Border", "Fringe", "Backing")),
    "Other Home Textile": ("Use", ("Covering", "Furnishing", "Display", "Unverified"), ("Main textile", "Edge", "Backing", "Fastener")),
    "Vase": ("Profile", ("Bottle", "Ovoid", "Cylindrical", "Unverified"), ("Body", "Neck", "Lip", "Foot")),
    "Jar": ("Closure", ("Lid", "Stopper", "Open", "Unverified"), ("Body", "Mouth", "Shoulder", "Foot", "Lid")),
    "Pitcher": ("Pouring lip", ("Pinched lip", "Formed spout", "Unverified"), ("Body", "Spout", "Handle", "Foot")),
    "Cup": ("Handle configuration", ("Handleless", "Single handle", "Two handles", "Unverified"), ("Bowl", "Rim", "Handle", "Foot")),
    "Teapot": ("Lid style", ("Lift-off", "Hinged", "Unverified"), ("Body", "Spout", "Handle", "Lid", "Foot")),
    "Cooking Pot": ("Handle configuration", ("Single handle", "Paired handles", "Handleless", "Unverified"), ("Body", "Rim", "Handles", "Lid", "Base")),
    "Tile": ("Use", ("Wall", "Floor", "Decorative panel", "Unverified"), ("Face", "Edge", "Back")),
    "Tray": ("Handle configuration", ("Integrated", "Attached", "Handleless", "Unverified"), ("Serving surface", "Rim", "Handles", "Feet")),
    "Basket": ("Weave structure", ("Coiled", "Twined", "Plaited", "Wicker weave", "Unverified"), ("Base", "Wall", "Rim", "Handle", "Lid")),
    "Box": ("Lid attachment", ("Lift-off", "Hinged", "Sliding", "Unverified"), ("Body", "Lid", "Hinges", "Latch", "Interior")),
    "Storage Chest": ("Lid attachment", ("Hinged", "Lift-off", "Unverified"), ("Body", "Lid", "Hinges", "Lock", "Feet", "Interior")),
    "Mat": ("Structure", ("Plaited", "Woven", "Coiled", "Unverified"), ("Field", "Edge binding", "Backing")),
    "Ring": ("Setting", ("Bezel", "Prong", "No setting", "Unverified"), ("Band", "Setting", "Stone", "Decoration")),
    "Bracelet": ("Closure", ("Open cuff", "Clasp", "Continuous loop", "Unverified"), ("Band", "Clasp", "Links", "Charm")),
    "Earrings": ("Fastening", ("Hook", "Post", "Clip", "Hoop", "Unverified"), ("Fastener", "Main body", "Drop", "Setting")),
    "Brooch": ("Fastening", ("Pin and catch", "Clasp", "Unverified"), ("Face", "Pin", "Catch", "Setting")),
    "Drum": ("Membranes", ("Single head", "Double head", "Unverified"), ("Shell", "Drumhead", "Rim", "Tension cords")),
    "Flute": ("Air inlet", ("Side-blown", "End-blown", "Duct", "Unverified"), ("Tube", "Mouthpiece", "Finger holes", "End cap")),
    "Lute": ("String arrangement", ("Single courses", "Paired courses", "Unverified"), ("Body", "Soundboard", "Neck", "Bridge", "Pegs", "Strings")),
    "Mask": ("Coverage", ("Full face", "Half face", "Head covering", "Unverified"), ("Face", "Eye openings", "Attachments", "Strap")),
    "Puppet": ("Control method", ("Rod", "String", "Hand", "Unverified"), ("Head", "Body", "Limbs", "Costume", "Controls")),
    "Spoon": ("Use", ("Serving", "Eating", "Cooking", "Ceremonial", "Unverified"), ("Bowl", "Handle", "Terminal")),
    "Lamp": ("Light source", ("Oil", "Candle", "Electric", "Unverified"), ("Base", "Stem", "Reservoir", "Wick holder", "Shade")),
    "Stool": ("Support configuration", ("Three legs", "Four legs", "Pedestal", "Unverified"), ("Seat", "Legs", "Stretchers")),
    "Fishing Harpoon": ("Head configuration", ("Fixed head", "Detachable head", "Unverified"), ("Shaft", "Head", "Binding")),
    "Mirror": ("Mounting", ("Handheld", "Wall-mounted", "Freestanding", "Unverified"), ("Reflective surface", "Frame", "Backing", "Handle")),
    "Frame": ("Display orientation", ("Portrait", "Landscape", "Both", "Unverified"), ("Frame", "Backing", "Mount", "Hanging fixture")),
    "Ritual Object": ("Object silhouette", ("Vessel", "Figure", "Textile", "Other form", "Unverified"), ("Body", "Base", "Decoration", "Attachment")),
    "Toy": ("Movement", ("Static", "Wheeled", "Articulated", "Unverified"), ("Body", "Wheels", "Joints", "Accessories")),
    "Door": ("Construction", ("Panelled", "Boarded", "Carved panel", "Unverified"), ("Leaf", "Frame", "Hinges", "Handle", "Lock")),
    "Planter": ("Drainage", ("One opening", "Multiple openings", "None visible", "Unverified"), ("Body", "Rim", "Base", "Saucer")),
    "Apron": ("Tie style", ("Waist ties", "Neck and waist ties", "Cross-back", "Unverified"), ("Body", "Ties", "Pocket", "Trim")),
    "Broom": ("Head structure", ("Bound bundle", "Flat head", "Unverified"), ("Handle", "Bristles", "Binding")),
    "Garden Tool": ("Working end", ("Blade", "Tines", "Scoop", "Other", "Unverified"), ("Handle", "Working end", "Joint")),
    "Electrical Appliance": ("Function", ("Lighting", "Heating", "Food preparation", "Other", "Unverified"), ("Housing", "Controls", "Attachment", "Power lead")),
    "Other Craft": ("Primary use", ("Decorative", "Household", "Wearable", "Ceremonial", "Unverified"), ("Body", "Base", "Handle", "Lid", "Decoration")),
}

for object_type, (field, choices, parts) in _TYPE_DETAIL.items():
    TYPE_FIELDS.setdefault(object_type, {}).setdefault(field, choices)
    PART_SUGGESTIONS[object_type] = parts
