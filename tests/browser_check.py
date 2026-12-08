"""Exercise the app through HTTP and optionally capture its actual rendered UI."""

from __future__ import annotations

import argparse
import csv
import json
import shutil
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from urllib.request import urlopen

from playwright.sync_api import expect, sync_playwright


ROUTES = ("overview", "statements", "profit", "solvency", "growth", "cash", "dupont", "insights", "sources")


def assert_no_horizontal_scroll(page):
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1")


def open_route(page, url, name):
    page.goto(f"{url}#{name}")
    expect(page.locator("#page-root")).to_be_visible()
    expect(page.locator(f"[data-nav={name}]").first).to_have_attribute("aria-current", "page")
    expect(page.locator("#page-root h1")).to_be_visible()


def verify_application(browser, url, years, screenshots):
    page = browser.new_page(viewport={"width": 1440, "height": 1080}, device_scale_factor=1)
    errors = []
    remote_requests = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("response", lambda response: errors.append(f"HTTP {response.status} {response.url}") if response.status >= 400 else None)
    local_origin = urlsplit(url).netloc

    def check_origin(request):
        target = urlsplit(request.url)
        if target.scheme in {"http", "https"} and target.netloc != local_origin:
            remote_requests.append(request.url)

    page.on("request", check_origin)
    open_route(page, url, "overview")
    year_control = page.locator("#year-select")
    expect(year_control).to_have_value(str(years[-1]))
    expect(page.locator("#page-root")).to_contain_text("微软")
    expect(page.locator("#page-root")).to_contain_text("软件、云服务及设备")
    chart_year = page.locator("[data-chart-year]:visible").last
    expect(chart_year).to_be_visible()
    chart_year.focus()
    expect(chart_year).to_be_focused()
    expect(page.locator("[role=tooltip]:visible")).to_be_visible()
    chart_year.press("ArrowLeft")
    expect(page.locator("[data-chart-year]:visible").nth(-2)).to_be_focused()
    page.keyboard.press("Escape")
    expect(page.locator("[role=tooltip]:visible")).to_have_count(0)
    chart_year.hover()
    expect(page.locator("[role=tooltip]:visible")).to_be_visible()

    legend_item = page.locator(".legend-button").first
    legend_item.click()
    expect(legend_item).to_have_attribute("aria-pressed", "false")
    legend_item.click()
    expect(legend_item).to_have_attribute("aria-pressed", "true")

    for chart in ("cash", "profit", "performance"):
        page.locator(f"[data-chart-tab={chart}]").click()
        expect(page.locator("[data-chart-year]:visible").last).to_be_visible()

    range_control = page.locator("#range-select")
    ranges = [value for value in range_control.locator("option").evaluate_all("options => options.map(option => option.value)") if value]
    assert len(ranges) >= 2, "Date range control requires multiple options"
    original_range = range_control.input_value()
    original_count = page.locator("[data-chart-year]:visible").count()
    range_control.select_option(next(value for value in ranges if value != original_range))
    assert page.locator("[data-chart-year]:visible").count() != original_count
    range_control.select_option(original_range)
    year_control.select_option(str(years[-2]))
    expect(page.locator("#page-root")).to_contain_text(str(years[-2]))
    year_control.select_option(str(years[-1]))
    assert_no_horizontal_scroll(page)

    if screenshots:
        screenshots.mkdir(parents=True, exist_ok=True)
        page.evaluate("document.activeElement?.blur()")
        page.mouse.move(4, 4)
        page.evaluate("document.fonts.ready")
        page.screenshot(path=screenshots / "dashboard.png")

    open_route(page, url, "statements")
    for statement in ("balance", "cash", "segments", "income"):
        page.locator(f"[data-statement={statement}]").click()
        expect(page.locator("table tbody tr").first).to_be_visible()

    if screenshots:
        page.screenshot(path=screenshots / "statements.png")

    search = page.locator("#statement-search")
    row_count = page.locator("table tbody tr").count()
    search.fill("营业收入")
    expect(page.locator("table tbody")).to_contain_text("营业收入")
    assert page.locator("table tbody tr").count() < row_count
    page.locator("[data-provenance=revenue]").click()
    provenance = page.get_by_role("dialog")
    expect(provenance).to_contain_text("Total revenue")
    expect(provenance.get_by_role("link", name="打开原始年报")).to_have_attribute(
        "href", "https://www.microsoft.com/investor/reports/ar26/index.html#income-statements"
    )
    page.keyboard.press("Escape")
    expect(provenance).to_be_hidden()
    search.fill("未披露科目测试")
    expect(page.locator("table tbody")).to_contain_text("没有找到匹配")
    search.fill("")
    assert page.locator("table tbody tr").count() == row_count

    sortable = page.locator("table th button").last
    expect(sortable).to_be_visible()
    first_row = page.locator("table tbody tr").first.inner_text()
    sortable.click()
    if page.locator("table tbody tr").first.inner_text() == first_row:
        sortable.click()
        assert page.locator("table tbody tr").first.inner_text() != first_row

    with page.expect_download() as event:
        page.locator("#export-csv").click()
    download = event.value
    assert download.suggested_filename.endswith(".csv")
    with download.path().open(encoding="utf-8-sig", newline="") as file:
        csv_rows = list(csv.reader(file))
    assert len(csv_rows) > 1 and len(csv_rows[0]) >= 3
    assert any("331839" in value.replace(",", "") for row in csv_rows for value in row), "FY2026 revenue must appear in exported USD millions"

    year_control.select_option(str(years[0]))
    page.locator("[data-statement=segments]").click()
    expect(page.locator("table tbody")).to_contain_text("N/A")

    for route in ROUTES[2:]:
        open_route(page, url, route)
        assert_no_horizontal_scroll(page)
        if route == "dupont":
            expect(page.get_by_role("heading", name="杜邦三因素分解")).to_be_visible()

    formula_search = page.locator("#formula-search")
    expect(formula_search).to_be_visible()
    formula_search.fill("杜邦")
    expect(page.locator("#page-root")).to_contain_text("杜邦")
    formula_search.fill("")
    assert not errors, errors
    assert not remote_requests, remote_requests
    page.close()


def verify_mobile(browser, url):
    page = browser.new_page(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
    open_route(page, url, "overview")
    menu = page.get_by_role("button", name="打开导航")
    menu.click()
    page.get_by_role("navigation").get_by_role("link", name="三大财务报表").click()
    expect(page.locator("#page-root h1")).to_have_text("三大财务报表")
    expect(menu).to_have_attribute("aria-expanded", "false")
    for route in ("overview", "statements", "dupont", "sources"):
        open_route(page, url, route)
        assert_no_horizontal_scroll(page)
    page.close()


def verify_missing_data_file(browser, url):
    page = browser.new_page()
    page.route("**/public/data/dashboard.json", lambda route: route.fulfill(status=404, body=""))
    page.goto(url)
    expect(page.locator("#page-root h1")).to_have_text("财务数据暂时无法加载")
    expect(page.locator("#page-root")).to_have_attribute("aria-busy", "false")
    page.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default="http://127.0.0.1:3000/")
    parser.add_argument("--screenshots", type=Path)
    arguments = parser.parse_args()
    url = arguments.url.rstrip("/") + "/"
    with urlopen(urljoin(url, "public/data/dashboard.json"), timeout=10) as response:
        data = json.load(response)
    years = sorted(map(int, data["years"]))

    with sync_playwright() as playwright:
        chromium = shutil.which("chromium") or shutil.which("chromium-browser")
        browser = playwright.chromium.launch(executable_path=chromium, args=["--no-sandbox"])
        verify_application(browser, url, years, arguments.screenshots)
        print("Desktop navigation, controls, charts, statements, CSV and formulas passed.")
        verify_mobile(browser, url)
        print("Mobile 390 × 844 navigation and layout passed on four routes.")
        verify_missing_data_file(browser, url)
        print("Missing data file produces a visible application error state.")
        browser.close()


if __name__ == "__main__":
    main()
