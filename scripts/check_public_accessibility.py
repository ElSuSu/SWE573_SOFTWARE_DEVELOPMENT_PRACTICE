"""Audit signed-out pages at desktop and mobile widths on an isolated app."""
import json
import os
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


def audit(page, screen, width):
    page.add_script_tag(path=os.environ["AXE_SCRIPT"])
    result = page.evaluate("""async () => {
        const result = await axe.run(document, {
            runOnly: {type: 'tag', values: ['wcag2a','wcag2aa','wcag21a','wcag21aa']},
            resultTypes: ['violations']
        })
        return result.violations.map(rule => ({
            id: rule.id, impact: rule.impact, help: rule.helpUrl,
            affected: rule.nodes.map(node => ({target: node.target, reason: node.failureSummary}))
        }))
    }""")
    for rule in result:
        print(f"{screen} {width}px: {rule['id']} ({rule['impact']}, {len(rule['affected'])} affected)")
        for node in rule["affected"]:
            print(f"  {node['target']}: {node['reason']}")
    return result


def main():
    results = {}
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        for width in (390, 1280):
            page = browser.new_page(viewport={"width": width, "height": 900})
            page.goto("http://127.0.0.1:5173/")
            expect(page.get_by_role("heading", name="Discover Crafts Around the World")).to_be_visible()
            results[f"explore-{width}"] = audit(page, "Explore", width)
            page.get_by_role("button", name="Register", exact=True).click()
            expect(page.get_by_role("dialog", name="Account access")).to_be_visible()
            results[f"register-{width}"] = audit(page, "Register", width)
            page.close()
        browser.close()
    Path("accessibility-report.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    if any(results.values()):
        raise SystemExit("Accessibility findings on the audited public screens")
    print("All four public-screen checks passed.")


if __name__ == "__main__":
    main()
