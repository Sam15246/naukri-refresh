"""Refresh the Naukri resume headline with a small wording change.

Runs on GitHub Actions (or any computer). Reads the login from environment
variables NAUKRI_EMAIL and NAUKRI_PASSWORD, which you store as GitHub secrets.
It only edits the resume headline. Nothing else on the profile is touched.
"""

import os
import sys
from datetime import datetime, timedelta, timezone

from playwright.sync_api import TimeoutError as PWTimeout
from playwright.sync_api import sync_playwright

IST = timezone(timedelta(hours=5, minutes=30))
LAST_WORKING_DAY = datetime(2027, 1, 15, tzinfo=IST).date()

# Five honest versions of the same headline. Only the wording changes.
VARIANTS = [
    "Java Backend Engineer (2.5 yrs) | Spring Boot, Microservices, REST APIs, API Integration, Kubernetes, OAuth2/JWT | Building AI Agents (LangChain, GitHub Copilot) | Serving notice, LWD 15 Jan 2027",
    "Java Backend Engineer (2.5 yrs) | Spring Boot, Microservices, REST APIs, API Integration, Kubernetes, OAuth2/JWT | Building AI Agents (LangChain, GitHub Copilot) | Serving notice, last day 15 Jan 2027",
    "Java Backend Engineer (2.5 yrs) | Spring Boot, Microservices, REST APIs, Kubernetes, API Integration, OAuth2/JWT | Building AI Agents (LangChain, GitHub Copilot) | Serving notice, LWD 15 Jan 2027",
    "Backend Engineer, Java (2.5 yrs) | Spring Boot, Microservices, REST APIs, API Integration, Kubernetes, OAuth2/JWT | Building AI Agents (LangChain, GitHub Copilot) | Serving notice, LWD 15 Jan 2027",
    "Java Backend Engineer (2.5 yrs) | Spring Boot, Microservices, REST APIs, API Integration, Kubernetes, OAuth2/JWT | Building AI agents with LangChain & GitHub Copilot | Serving notice, LWD 15 Jan 2027",
]

LOGIN_URL = "https://www.naukri.com/nlogin/login"
PROFILE_URL = "https://www.naukri.com/mnjuser/profile"
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)


def pick_variant(current: str, now: datetime) -> str:
    """Pick a version different from the current headline, rotating by hour."""
    start = now.hour % len(VARIANTS)
    for step in range(len(VARIANTS)):
        candidate = VARIANTS[(start + step) % len(VARIANTS)]
        if candidate.strip() != (current or "").strip():
            return candidate
    return VARIANTS[0]


def first_visible(page, selectors, timeout=15000):
    """Return the first selector that becomes visible."""
    for sel in selectors:
        try:
            loc = page.locator(sel).first
            loc.wait_for(state="visible", timeout=timeout)
            return loc
        except PWTimeout:
            continue
    raise RuntimeError(f"None of these were found on the page: {selectors}")


def describe_page(page):
    """Short, safe description of the page (used only before login)."""
    try:
        text = " ".join(page.locator("body").inner_text(timeout=5000).split())[:300]
    except Exception:  # noqa: BLE001
        text = "(no readable text)"
    return f"title='{page.title()}' url='{page.url.split('?')[0]}' text='{text}'"


def login(page, email, password):
    page.goto(LOGIN_URL, wait_until="domcontentloaded")
    try:
        page.wait_for_load_state("networkidle", timeout=20000)
    except PWTimeout:
        pass
    try:
        field = first_visible(page, ["#usernameField", "input[placeholder*='Email' i]",
                                     "input[type='email']", "form input[type='text']"])
    except RuntimeError:
        raise RuntimeError("Login form not shown. Naukri sent this page instead: " + describe_page(page))
    field.fill(email)
    first_visible(page, ["#passwordField", "input[type='password']"]).fill(password)
    first_visible(page, ["button[type='submit']:has-text('Login')", "button:has-text('Login')"]).click()
    try:
        page.wait_for_url("**/mnjuser/**", timeout=30000)
    except PWTimeout:
        text = page.content().lower()
        if "otp" in text:
            raise RuntimeError("Naukri asked for an OTP. Log in once from your phone or laptop, then rerun.")
        if "captcha" in text:
            raise RuntimeError("Naukri showed a captcha, so the login was blocked this time.")
        raise RuntimeError("Login did not finish. Check NAUKRI_EMAIL and NAUKRI_PASSWORD secrets.")


def refresh_headline(page, now):
    page.goto(PROFILE_URL, wait_until="domcontentloaded")
    first_visible(page, ["span.edit.icon[aria-label='Edit resume headline']",
                         ".widgetHead:has(.widgetTitle:text-is('Resume headline')) .edit"]).click()
    box = first_visible(page, ["form[name='resumeHeadlineForm'] textarea", "textarea#resumeHeadline"])
    current = box.input_value()
    new = pick_variant(current, now)
    box.fill(new)
    first_visible(page, ["form[name='resumeHeadlineForm'] button[type='submit']"]).click()
    page.wait_for_timeout(4000)
    page.reload(wait_until="domcontentloaded")
    page.wait_for_timeout(3000)
    visible_text = " ".join(page.locator("body").inner_text().split())
    if " ".join(new.split()) not in visible_text:
        raise RuntimeError("Saved, but the new headline was not found on the profile afterwards.")
    return VARIANTS.index(new) + 1


def main():
    now = datetime.now(IST)
    if now.date() > LAST_WORKING_DAY:
        print("After 15 Jan 2027: 'Serving notice' is no longer true. Not editing. Update the variants first.")
        return 0

    email = os.environ.get("NAUKRI_EMAIL")
    password = os.environ.get("NAUKRI_PASSWORD")
    if not email or not password:
        print("Missing NAUKRI_EMAIL or NAUKRI_PASSWORD.")
        return 1

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True,
                                    args=["--disable-blink-features=AutomationControlled"])
        context = browser.new_context(user_agent=USER_AGENT, locale="en-IN",
                                      timezone_id="Asia/Kolkata",
                                      viewport={"width": 1366, "height": 768})
        context.add_init_script(
            "Object.defineProperty(navigator, 'webdriver', {get: () => undefined});")
        page = context.new_page()
        try:
            login(page, email, password)
            number = refresh_headline(page, now)
            print(f"OK: saved headline version {number} at {now:%Y-%m-%d %H:%M} IST.")
            return 0
        except Exception as exc:  # noqa: BLE001
            print(f"FAILED: {exc}")
            return 1
        finally:
            browser.close()


if __name__ == "__main__":
    sys.exit(main())
