"""Render frozen LiveBench inputs in the site's production client."""
import argparse
import hashlib
import json
from pathlib import Path
from urllib.parse import urlparse

from playwright.sync_api import sync_playwright

from replay import RELEASES

ROOT = Path(__file__).resolve().parent
SOURCES = {"categories.json", "table.csv"}


def render(browser, date, mode, ignore_https_errors=False):
    context = browser.new_context(ignore_https_errors=ignore_https_errors)
    requests = set()

    def serve(route):
        path = urlparse(route.request.url).path
        name = path.rsplit("/", 1)[-1]
        if path != f"/data/{date}/{name}" or name not in SOURCES:
            route.continue_()
            return
        requests.add(name)
        if name != "categories.json" or mode == "published":
            route.fulfill(path=ROOT / date / name)
            return
        categories = json.loads((ROOT / date / name).read_text())
        if mode == "equal":
            categories.pop("_overall_weights", None)
        else:
            del categories["_overall_weights"]["Long Agentic"]
        route.fulfill(json=categories)

    try:
        page = context.new_page()
        page.route("https://livebench.ai/data/**", serve)
        formatted_date = f"{date[:4]}-{date[4:6]}-{date[6:]}"
        with page.expect_response(
            lambda response: "/static/js/main." in urlparse(response.url).path
        ) as bundle:
            page.goto(f"https://livebench.ai/#/release/{formatted_date}")
        rows = page.locator("#lb-leaderboard tbody tr")
        rows.first.wait_for()
        scores = rows.evaluate_all(
            "(rows) => rows.filter(row => row.cells.length > 3).map(row => "
            "Array.from(row.cells).slice(0, 3).map(cell => cell.innerText.trim()))"
        )
        if not scores or not {"table.csv", "categories.json"} <= requests:
            raise RuntimeError(f"{date} {mode}: leaderboard did not use both pinned score inputs")
        return {
            "date": date,
            "mode": mode,
            "bundle": bundle.value.url,
            "bundle_sha256": hashlib.sha256(bundle.value.body()).hexdigest(),
            "rows": scores,
        }
    finally:
        context.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--chromium")
    parser.add_argument("--ignore-https-errors", action="store_true")
    args = parser.parse_args()
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=args.chromium)
        for date in RELEASES:
            modes = ("published", "equal", "long-agentic-1x") if date == "20261025" else (
                "published", "equal"
            )
            for mode in modes:
                print(json.dumps(render(browser, date, mode, args.ignore_https_errors)), flush=True)
