"""Verify a multipart draft through the editor and public craft detail."""
from io import BytesIO
from uuid import uuid4

from PIL import Image
from playwright.sync_api import expect, sync_playwright


def test_chess_set_draft_and_public_parts():
    suffix = uuid4().hex[:9]
    name = f"QA Chess Set {suffix}"
    photo = BytesIO()
    Image.new("RGB", (16, 16), (120, 78, 50)).save(photo, format="PNG")
    second_photo = BytesIO()
    Image.new("RGB", (16, 16), (35, 60, 25)).save(second_photo, format="PNG")

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        owner = browser.new_page()
        owner.set_default_timeout(7000)
        owner.goto("http://127.0.0.1:5173/")
        owner.get_by_role("button", name="Log in", exact=True).click()
        owner.get_by_role("button", name="New here? Create an account").click()
        owner.get_by_label("Username").fill(f"chess{suffix}")
        owner.get_by_label("Email").fill(f"chess{suffix}@example.com")
        owner.get_by_label("Password").fill("test-password-123")
        owner.get_by_role("button", name="Create account").click()
        owner.get_by_role("button", name="+ Add Craft").click()
        owner.get_by_label("Upload craft photos").set_input_files([
            {"name": "chess.png", "mimeType": "image/png", "buffer": photo.getvalue()},
            {"name": "chess-back.png", "mimeType": "image/png", "buffer": second_photo.getvalue()},
        ])
        expect(owner.locator(".portal-photo")).to_have_count(2)
        owner.get_by_label("Product Name").fill(name)
        owner.get_by_label("Category", exact=True).select_option(label="Games")
        types = owner.request.get("http://127.0.0.1:8000/api/v1/product-types").json()
        chess_type = next(item for item in types if item["name"] == "Chess Set")
        type_select = owner.get_by_label("Product Type", exact=True)
        if type_select.input_value() != str(chess_type["id"]):
            type_select.select_option(str(chess_type["id"]))
        owner.get_by_label("Photographed At").fill("Khazrati Imam Complex")
        owner.get_by_label("Origin is unverified").check()
        
        owner.get_by_label("Cultural Story").fill("Synthetic multipart test fixture.")
        owner.get_by_label("Describe by parts").check()
        for part_name, selections in [
            ("Board", ("Wood", "Finishing")),
            ("Pieces", ("Painting",)),
        ]:
            owner.get_by_label("Part to add").select_option(part_name)
            owner.get_by_role("button", name="Add Part", exact=True).click()
            part = owner.locator(".craft-part").filter(has=owner.locator("summary", has_text=part_name))
            for label in selections:
                part.get_by_label(label, exact=True).check()
            if part_name == "Board":
                expect(part.get_by_text("Describe the arrangement of squares", exact=False)).to_be_visible()
                tools_help = part.get_by_text("Tool definitions", exact=True)
                chisel_help = part.get_by_text("A cutting tool with a sharpened edge", exact=False)
                expect(chisel_help).to_be_hidden()
                tools_help.focus()
                tools_help.press("Space")
                expect(chisel_help).to_be_visible()
                tools_help.click()
                expect(chisel_help).to_be_hidden()

        owner.get_by_role("button", name="Save as Draft", exact=True).click()
        owner.get_by_role("button", name="Drafts", exact=True).click()
        expect(owner.get_by_text(name, exact=True)).to_be_visible()
        owner.get_by_role("button", name="Edit", exact=True).click()
        expect(owner.get_by_label("Photographed At")).to_have_value("Khazrati Imam Complex")
        expect(owner.get_by_label("Describe by parts")).to_be_checked()
        for part_name, selection in [("Board", "Wood"), ("Pieces", "Painting")]:
            part = owner.locator(".craft-part").filter(has=owner.locator("summary", has_text=part_name))
            part.locator(":scope > summary").click()
            expect(part.get_by_label(selection, exact=True)).to_be_checked()
        owner.get_by_role("button", name="Publish", exact=True).click()
        expect(owner.get_by_role("alert")).to_have_count(0)
        owner.get_by_role("button", name="Published", exact=True).click()
        expect(owner.get_by_text(name, exact=True)).to_be_visible()

        visitor = browser.new_page(viewport={"width": 390, "height": 844})
        visitor.set_default_timeout(7000)
        visitor.goto("http://127.0.0.1:5173/")
        visitor.get_by_placeholder("Search crafts, materials, locations...").fill(name)
        visitor.locator(".portal-card").filter(has_text=name).click()
        gallery = visitor.get_by_role("region", name="Craft photographs")
        photo_button = gallery.get_by_role("button", name="Enlarge photo")
        photo_button.evaluate("""target => {
            const touch = (clientX) => new Touch({ identifier: 0, target, clientX, clientY: 100 });
            target.dispatchEvent(new TouchEvent('touchstart', { touches: [touch(180)], bubbles: true }));
            target.dispatchEvent(new TouchEvent('touchend', { changedTouches: [touch(85)], bubbles: true }));
        }""")
        expect(gallery.get_by_role("button", name="Photo 2")).to_have_attribute("aria-pressed", "true")
        visitor.get_by_text("Locations", exact=True).click()
        expect(visitor.get_by_text("Khazrati Imam Complex", exact=False)).to_be_visible()
        visitor.get_by_text("Parts (2)", exact=True).click()
        assert visitor.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
        for part_name, selection in [("Board", "Wood"), ("Pieces", "Painting")]:
            part = visitor.locator(".craft-part").filter(has=visitor.locator("summary", has_text=part_name))
            part.locator(":scope > summary").click()
            expect(part).to_have_attribute("open", "")
            expect(part.locator(".craft-section-fields")).to_contain_text(selection)
        browser.close()
