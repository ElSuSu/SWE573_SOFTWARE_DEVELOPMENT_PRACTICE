"""Capture the public catalog and photo credits for the release report."""
import json
from pathlib import Path
from urllib.parse import urlencode

from playwright.sync_api import expect, sync_playwright

SITE = "https://indigenouscraft-swe573.onrender.com"
OUTPUT = Path("release-evidence")


def main():
    OUTPUT.mkdir(exist_ok=True)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(viewport={"width": 1280, "height": 900})
        page.set_default_timeout(90000)
        page.goto(SITE, wait_until="domcontentloaded", timeout=90000)
        expect(page.locator(".portal-card").first).to_be_visible(timeout=90000)
        page.screenshot(path=OUTPUT / "live-explore.png", full_page=True)

        products = []
        while True:
            query = urlencode({"limit": 100, "offset": len(products), "sort": "oldest"})
            response = page.request.get(f"{SITE}/api/v1/products?{query}")
            if not response.ok:
                raise RuntimeError(f"Public catalog returned {response.status}")
            batch = response.json()
            products.extend(batch)
            if len(batch) < 100:
                break

        photos = [
            {
                "craft_id": craft["id"], "craft": craft["name"], "position": position,
                "image_url": image["image_url"], "caption": image.get("caption"),
                "source_name": image.get("source_name"), "source_url": image.get("source_url"),
            }
            for craft in products
            for position, image in enumerate(craft["images"], start=1)
        ]
        (OUTPUT / "public-photo-credits.json").write_text(
            json.dumps(photos, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        missing = sum(not (photo["source_name"] or photo["source_url"]) for photo in photos)
        print(f"{len(products)} published crafts, {len(photos)} photographs, {missing} without credit or source URL.")

        gaps = []
        for craft in products:
            positions = [
                index for index, image in enumerate(craft["images"], start=1)
                if not (image.get("source_name") or image.get("source_url"))
            ]
            if positions:
                gaps.append({"id": craft["id"], "name": craft["name"], "positions": positions})
        (OUTPUT / "missing-photo-credits.json").write_text(
            json.dumps(gaps, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        print("Photo credit review " + json.dumps(gaps, ensure_ascii=True))

        # The demo walkthrough uses the published multipart chess set.
        chess = next(craft for craft in products if craft["id"] == 18)
        page.goto(f"{SITE}/?product=18", wait_until="domcontentloaded")
        expect(page.get_by_role("heading", name=chess["name"], exact=True)).to_be_visible()
        expect(page.get_by_role("region", name="Craft photographs").locator("img").first).to_be_visible()
        page.screenshot(path=OUTPUT / "live-chess-detail.png", full_page=True)
        browser.close()


if __name__ == "__main__":
    main()
