"""Optional browser test on synthetic HTML. See tools/README.md."""
from playwright.sync_api import sync_playwright
from tools.bm3_workflow import inspect_login


def main():
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        try:
            context = browser.new_context(offline=True, java_script_enabled=False)
            page = context.new_page()
            for warning, expected in [
                ("", "email_form"),
                ("Please complete the check to continue.", "verification_required"),
                ("The security check didn't pass.", "verification_rejected"),
            ]:
                page.set_content(f"""
                    <label>Email address<input></label>
                    <button>Continue with email</button>
                    <span>{warning}</span>
                """)
                observed = inspect_login(page)
                if observed != expected:
                    raise AssertionError((expected, observed))
                print(observed)
        finally:
            browser.close()


if __name__ == "__main__":
    main()
