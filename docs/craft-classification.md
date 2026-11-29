# Categories, subtypes and components

The editor groups existing Product Types into broad families. A product retains a single Product Type, and new types offer an optional Subtype in either description mode. Parts describe visible features or distinct components. A visible feature can belong to the same physical piece.

Olcay's SWE573 project uses Category and CraftType lookup models. This project adapts that distinction to its existing Product Type and attribute structure. [Reference model](https://github.com/OlcayISIK/SWE573-SoftwareDevelopmentPratice/blob/main/backend/crafts/models.py)

| Object | Family → Product Type → Subtype | Suggested parts and observations |
| --- | --- | --- |
| Dark green pomegranate ornament | Decor → Decorative Object → Pomegranate ornament | Body, Crown, Decorative band. Glossy appearance, spiral band, raised dots. A removable lid needs confirmation. |
| Gold-colored bust with birds | Decor → Sculpture → Bust | Main figure (gold color), Bird figures (silver color), Base (black). The surface color does not establish metal content. |
| Crescent and star panel | Decor → Decorative Plaque → String art plaque | Wood backing, Thread motif, Nail outline, Display stand. Crescent and star, red thread, silver-colored nail heads. |
| Figure holding fruit | Decor → Sculpture → Figurine | Main figure, Headwear, Clothing, Basket. Multicolored clothing and fruit. The sculpture's material and origin need verification. |
| Marrakech lip color | Personal care → Cosmetic Object → Wet-activated lip color | Color dish and Conical lid. Moisten with water, per contributor. Record Marrakech as purchase context in Cultural Story. Confirm the production origin and ingredient claims separately. |
| Blue and turquoise decorative plate | Tableware → Plate → Decorative plate | Center, Border, Rim. Radial rosette, floral motifs, scalloped rim. Place of production and painting technique need verification. |
| Turkish coffee cup set | Tableware → Drinkware Set → Turkish coffee cup set | Cup insert, Cup holder, Lid, Saucer. Silver-colored holder, openwork, relief decoration. Silver content requires verification. |

Use Other Craft when none of the product types fits. Use a custom part name for a new component and the existing Other / Add New controls for missing choices. Add a product type when several objects need a repeatable set of fields.

## Search

General search checks the title, Cultural Story, cultural origin, photographed location, Product Type, selected materials/techniques/processes, attribute values including Subtype, and part names and selections. Matching titles rank first. Selected Turkish aliases include ruj, nar, filografi and Türk kahvesi. Turkish diacritics and dotted or dotless I are normalized in text search. An exact family name also retrieves its Product Types. The advanced Location field filters cultural origin. Photo and purchase locations describe separate facts. The form retains English navigation and shows Turkish names in the Product Type picker.
