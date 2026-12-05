"""Verify the contributor's custom taxonomy and incomplete drafts on a phone-sized screen."""
from uuid import uuid4

import pytest
from playwright.sync_api import expect, sync_playwright


@pytest.mark.parametrize("category", ["Personal care", "Other"])
def test_custom_type_reopens_in_incomplete_draft(category):
    suffix = uuid4().hex[:8]
    name = f"Travel case {suffix}"
    new_type = f"Handwoven case {suffix}"
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(viewport={"width": 390, "height": 844}, has_touch=True)
        try:
            page.goto("http://127.0.0.1:5173/")
            register = page.get_by_role("button", name="Register", exact=True)
            register.press("Enter")
            dialog = page.get_by_role("dialog", name="Account access")
            expect(dialog).to_be_visible()
            page.keyboard.press("Escape")
            expect(dialog).not_to_be_visible()
            expect(register).to_be_focused()
            register.press("Enter")
            dialog.get_by_label("Username").fill("maker" + suffix)
            dialog.get_by_label("Email").fill(f"maker{suffix}@example.org")
            dialog.get_by_label("Password").fill("example-password")
            dialog.get_by_role("button", name="Create account").click()
            page.get_by_role("button", name="+ Add Craft").click()
            page.get_by_label("Product Name").fill(name)
            family = page.get_by_label("Category", exact=True)
            product_type = page.get_by_label("Product Type", exact=True)
            family.select_option(label=category)
            if category == "Other":
                page.get_by_label("Custom category name").fill("Travel accessories")
            product_type.select_option("custom")
            page.get_by_label("New product type").fill(new_type)
            page.get_by_role("button", name="Add product type", exact=True).click()
            expect(product_type.locator("option:checked")).to_contain_text(new_type)
            subtype = page.get_by_label("Subtype (optional)", exact=True)
            subtype.select_option(label="Other")
            custom_subtype = page.get_by_label("Specify subtype (optional)")
            custom_subtype.fill("Fold-over pouch")
            page.get_by_role("button", name="Publish", exact=True).click()
            expect(page.get_by_role("alert")).to_contain_text("Photographs")
            page.get_by_role("button", name="Save as Draft").click()
            expect(page.get_by_role("heading", name="My Products")).to_be_visible()
            page.get_by_role("button", name="Edit", exact=True).click()
            expect(page.get_by_label("Product Name")).to_have_value(name)
            expect(custom_subtype).to_have_value("Fold-over pouch")
            expect(family).to_have_value(category)
            expect(product_type.locator("option:checked")).to_contain_text(new_type)
            if category == "Other":
                expect(page.get_by_label("Custom category name")).to_have_value("Travel accessories")
        finally:
            browser.close()
