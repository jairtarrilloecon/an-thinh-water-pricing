"""Export SVG, PNG, and vector PDF from the self-contained D3 chart."""

from __future__ import annotations

from pathlib import Path
import shutil

from build_policy_comparison_d3 import ROOT, build


def browser_executable() -> str | None:
    for name in ("google-chrome", "chromium", "chromium-browser"):
        executable = shutil.which(name)
        if executable:
            return executable
    mac_chrome = Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
    return str(mac_chrome) if mac_chrome.exists() else None


def export() -> None:
    try:
        from playwright.sync_api import sync_playwright
    except ImportError as error:
        raise SystemExit(
            "Static export needs Playwright: python3 -m pip install playwright"
        ) from error

    html_path = build()
    stem = ROOT / "outputs" / "fig_policy_comparison_d3"
    with sync_playwright() as playwright:
        executable = browser_executable()
        if executable:
            browser = playwright.chromium.launch(headless=True, executable_path=executable)
        else:
            browser = playwright.chromium.launch(headless=True)
        try:
            page = browser.new_page(viewport={"width": 1280, "height": 650}, device_scale_factor=2)
            page.goto(html_path.as_uri())
            page.wait_for_function("window.__chartReady === true")
            svg = page.evaluate("window.getPolicyComparisonSvg()")
            (stem.with_suffix(".svg")).write_text(svg, encoding="utf-8")
            page.locator("#chart").screenshot(path=str(stem.with_suffix(".png")))
            page.pdf(
                path=str(stem.with_suffix(".pdf")),
                width="1280px",
                height="650px",
                margin={"top": "0", "right": "0", "bottom": "0", "left": "0"},
                print_background=True,
            )
        finally:
            browser.close()


if __name__ == "__main__":
    export()
    print(ROOT / "outputs" / "fig_policy_comparison_d3.html")
    print(ROOT / "outputs" / "fig_policy_comparison_d3.svg")
    print(ROOT / "outputs" / "fig_policy_comparison_d3.png")
    print(ROOT / "outputs" / "fig_policy_comparison_d3.pdf")
