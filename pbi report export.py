"""
Power BI Paginated Report Automation (Playwright)
--------------------------------------------------
Assumes: Power BI Service (app.powerbi.com). If you're on Power BI Report
Server (on-prem SSRS-style), see the "REPORT SERVER VARIANT" notes at the
bottom of this file - the selectors and login step differ.

Flow: Login -> Open Report -> Set Relative Date = YTD -> Set Division
-> View Report -> Wait for data load -> Export -> Excel -> Save -> Rename _2026

WHAT YOU MUST ADJUST BEFORE RUNNING  (search for "# ADJUST")
-------------------------------------------------------------
1. REPORT_URL       - direct link to the paginated report
                       (Workspace > report > "Copy link", or the
                       reportEmbed URL with reportId/groupId/ctid)
2. USERNAME/PASSWORD or MFA handling in login()
3. Parameter pane selectors for Relative Date / Division
4. Export menu selectors
5. OUTPUT_DIR

IMPORTANT - AZURE AD / MFA
---------------------------
If your org requires MFA, a fully headless login will break. Two options:
  a) Run once with HEADLESS=False, log in manually when the browser pauses,
     then let the script save the session (storage_state.json) and reuse it
     on future runs (already wired up below) - avoids re-doing MFA every run.
  b) For a production/unattended pipeline, skip UI automation entirely and
     use the Power BI REST API with a service principal
     (POST /reports/{reportId}/ExportTo) - more robust than browser automation
     for scheduled jobs. Happy to write that version instead if useful.

Install (once):
    pip install playwright
    playwright install chromium
"""

import time
from pathlib import Path

from playwright.sync_api import sync_playwright, TimeoutError as PWTimeout

# ------------------------------------------------------------------
# CONFIG - edit these
# ------------------------------------------------------------------
REPORT_URL = "https://app.powerbi.com/groups/<groupId>/rdlreports/<reportId>"  # ADJUST
USERNAME = "your.email@company.com"       # ADJUST
PASSWORD = "your-password"                # ADJUST (better: pull from env/vault)

RELATIVE_DATE_VALUE = "YTD"
DIVISION_VALUE = "Corporate Properties Technology Infrastructure"

OUTPUT_DIR = Path(r"\\shared-drive\Reports\Output")   # ADJUST
BASE_FILENAME = "Report"                                # ADJUST
YEAR_SUFFIX = "_2026"

STORAGE_STATE_PATH = Path("pbi_session.json")  # caches login to skip MFA on reruns
HEADLESS = False
NAV_TIMEOUT_MS = 60_000
DATA_LOAD_TIMEOUT_MS = 120_000


def login(page):
    page.goto(REPORT_URL, timeout=NAV_TIMEOUT_MS)

    # If a cached session was loaded and we're already in, skip login
    if "login.microsoftonline.com" not in page.url:
        return

    # ADJUST - Microsoft login is multi-step: email -> Next -> password -> Sign in
    page.fill("input[type='email']", USERNAME)
    page.click("input[type='submit']")  # "Next"
    page.wait_for_timeout(1500)
    page.fill("input[type='password']", PASSWORD)
    page.click("input[type='submit']")  # "Sign in"

    # "Stay signed in?" prompt
    try:
        page.click("input[type='submit']", timeout=5000)  # "Yes"
    except PWTimeout:
        pass

    # If MFA appears here, HEADLESS must be False so you can approve it manually.
    page.wait_for_load_state("networkidle", timeout=NAV_TIMEOUT_MS)


def get_report_frame(page):
    """Power BI report content usually renders inside an iframe."""
    # ADJUST - the iframe name/selector; commonly has 'embedFrameLayout' or
    # is the only iframe on the page for a direct report link.
    frame_element = page.wait_for_selector("iframe", timeout=NAV_TIMEOUT_MS)
    frame = frame_element.content_frame()
    if frame is None:
        raise RuntimeError("Could not access report iframe - report may render inline. "
                            "Remove get_report_frame() calls and use `page` directly instead.")
    return frame


def open_parameters_pane(frame):
    # ADJUST - paginated reports show a parameters bar at the top;
    # sometimes it needs an explicit click to expand.
    toggle = frame.locator("button[aria-label='Parameters'], button:has-text('Parameters')")
    if toggle.count():
        toggle.first.click()


def set_relative_date_prompt(frame):
    # ADJUST - parameter dropdowns in PBI paginated reports are typically
    # <select> elements or custom comboboxes labeled with the parameter name.
    param = frame.locator("text='Relative Date'").locator(
        "xpath=following::*[self::select or @role='combobox'][1]"
    )
    param.click()
    frame.click(f"text='{RELATIVE_DATE_VALUE}'")


def set_division_filter(frame):
    # ADJUST - if Division allows multiple values, this may be a
    # checkbox-list dropdown ("Select All" + individual checkboxes) rather
    # than a single-select. Adjust to check the specific box instead.
    param = frame.locator("text='Division'").locator(
        "xpath=following::*[self::select or @role='combobox'][1]"
    )
    param.click()
    frame.click(f"text='{DIVISION_VALUE}'")


def run_report(frame):
    # ADJUST - "View Report" applies the parameter selections
    frame.click("button:has-text('View Report'), button[aria-label='View Report']")


def wait_for_data_load(frame):
    try:
        frame.wait_for_selector(".loading-spinner, [aria-label='Loading']", state="hidden",
                                 timeout=DATA_LOAD_TIMEOUT_MS)
    except PWTimeout:
        pass
    frame.page.wait_for_load_state("networkidle", timeout=DATA_LOAD_TIMEOUT_MS)
    frame.page.wait_for_timeout(2000)


def export_to_excel(page, frame, download_dir: Path) -> Path:
    # ADJUST - Export is usually under a toolbar "Export" or "File > Export" menu
    frame.click("button[aria-label='Export'], button:has-text('Export')")
    with page.expect_download(timeout=NAV_TIMEOUT_MS) as download_info:
        frame.click("text='Excel'")
    download = download_info.value
    target_path = download_dir / download.suggested_filename
    download.save_as(str(target_path))
    return target_path


def rename_with_year(filepath: Path, base_filename: str, suffix: str) -> Path:
    new_name = f"{base_filename}{suffix}{filepath.suffix}"
    new_path = filepath.with_name(new_name)
    if new_path.exists():
        new_path.unlink()
    filepath.rename(new_path)
    return new_path


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=HEADLESS)

        # Reuse a saved login session if we have one, to skip MFA on reruns
        if STORAGE_STATE_PATH.exists():
            context = browser.new_context(accept_downloads=True,
                                           storage_state=str(STORAGE_STATE_PATH))
        else:
            context = browser.new_context(accept_downloads=True)

        page = context.new_page()
        page.set_default_timeout(NAV_TIMEOUT_MS)

        try:
            print("Logging in (if needed)...")
            login(page)

            # Save session for next run (skips MFA if within token lifetime)
            context.storage_state(path=str(STORAGE_STATE_PATH))

            print("Waiting for report to render...")
            frame = get_report_frame(page)

            print("Opening parameters pane...")
            open_parameters_pane(frame)

            print("Setting Relative Date = YTD...")
            set_relative_date_prompt(frame)

            print("Setting Division filter...")
            set_division_filter(frame)

            print("Running report...")
            run_report(frame)

            print("Waiting for data load...")
            wait_for_data_load(frame)

            print("Exporting to Excel...")
            downloaded_file = export_to_excel(page, frame, OUTPUT_DIR)

            print(f"Renaming with {YEAR_SUFFIX}...")
            final_file = rename_with_year(downloaded_file, BASE_FILENAME, YEAR_SUFFIX)

            print(f"Done. Saved to: {final_file}")

        except Exception as e:
            timestamp = time.strftime("%Y%m%d_%H%M%S")
            error_shot = OUTPUT_DIR / f"error_{timestamp}.png"
            try:
                page.screenshot(path=str(error_shot))
                print(f"Error occurred - screenshot saved to {error_shot}")
            except Exception:
                pass
            raise e

        finally:
            context.close()
            browser.close()


if __name__ == "__main__":
    main()


# ------------------------------------------------------------------
# REPORT SERVER VARIANT (Power BI Report Server, on-prem)
# ------------------------------------------------------------------
# If this is Power BI Report Server instead of the cloud service:
#   - REPORT_URL points to something like:
#       http://your-server/reports/powerbi/YourReport
#   - There is no iframe - the report viewer is directly on the page,
#     so drop get_report_frame() and call page.* instead of frame.* everywhere
#   - Login may be Windows Integrated Auth. If so, skip login() entirely and
#     instead launch Chromium with a real Windows session, or pass
#     http_credentials to new_context() for basic auth:
#       context = browser.new_context(http_credentials={"username": "...", "password": "..."})
#   - Parameters render as plain HTML <select>/<input> elements in a
#     top toolbar labeled with each parameter name - same selector strategy
#     as set_relative_date_prompt()/set_division_filter() above, just without
#     the frame indirection.
#   - Export is a dropdown button labeled "Export" with format list
#     (Excel, PDF, Word, CSV, etc.) - same pattern as export_to_excel() above.
