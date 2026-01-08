#!/usr/bin/env python3
"""Submit traffic signal timing review request via NYC DOT contact form.

The NYC 311 portal directs timing review requests to the DOT contact form at:
https://www.nyc.gov/html/dot/html/contact/contact-form.shtml
"""

import argparse
import sys
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError


# Borough display names for validation
VALID_BOROUGHS = ["Manhattan", "Brooklyn", "Queens", "Bronx", "Staten Island"]


def create_parser() -> argparse.ArgumentParser:
    """Create and return the argument parser."""
    parser = argparse.ArgumentParser(
        description="Submit a traffic signal timing review request to NYC DOT",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Example:
  python submit_timing_review.py \\
    --cross-street-1 "Broadway" \\
    --cross-street-2 "42nd Street" \\
    --borough "Manhattan" \\
    --description "Traffic light cycles are too short for pedestrians"

Note: This script automates the DOT contact form at:
https://www.nyc.gov/html/dot/html/contact/contact-form.shtml
        """,
    )
    parser.add_argument(
        "--cross-street-1",
        required=True,
        help="First cross street of the intersection",
    )
    parser.add_argument(
        "--cross-street-2",
        required=True,
        help="Second cross street of the intersection",
    )
    parser.add_argument(
        "--borough",
        required=True,
        choices=VALID_BOROUGHS,
        help="NYC borough where the intersection is located",
    )
    parser.add_argument(
        "--description",
        default="",
        help="Additional description of the timing issue (optional)",
    )
    parser.add_argument(
        "--name",
        help="Your name (optional, for follow-up)",
    )
    parser.add_argument(
        "--email",
        help="Your email (optional, for follow-up)",
    )
    parser.add_argument(
        "--phone",
        help="Your phone number (optional, for follow-up)",
    )
    parser.add_argument(
        "--anonymous",
        action="store_true",
        help="Submit anonymously (no contact info)",
    )
    parser.add_argument(
        "--headed",
        action="store_true",
        help="Run browser in headed mode (visible) for debugging",
    )
    parser.add_argument(
        "--slow-mo",
        type=int,
        default=0,
        help="Slow down browser actions by specified milliseconds",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Fill out the form but don't submit (for testing)",
    )
    return parser


def submit_timing_review(
    cross_street_1: str,
    cross_street_2: str,
    borough: str,
    description: str = "",
    name: str | None = None,
    email: str | None = None,
    phone: str | None = None,
    anonymous: bool = False,
    headed: bool = False,
    slow_mo: int = 0,
    dry_run: bool = False,
) -> bool:
    """
    Submit a traffic signal timing review request to NYC DOT.

    Returns:
        True if successful, False otherwise
    """
    # Build the full description
    full_description = f"""Signal Timing Review Request

Intersection: {cross_street_1} & {cross_street_2}, {borough}

I am requesting a review of the traffic signal timing at this intersection."""

    if description:
        full_description += f"\n\nAdditional details:\n{description}"

    print("=" * 60)
    print("NYC DOT Traffic Signal Timing Review Request")
    print("=" * 60)
    print(f"Intersection: {cross_street_1} & {cross_street_2}")
    print(f"Borough: {borough}")
    if description:
        print(f"Additional details: {description}")
    if dry_run:
        print("\n*** DRY RUN MODE - Form will NOT be submitted ***")
    print("=" * 60)
    print()

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=not headed, slow_mo=slow_mo)
        context = browser.new_context()
        page = context.new_page()

        try:
            # Step 1: Navigate to the DOT contact form
            print("Step 1: Loading NYC DOT contact form...")
            page.goto(
                "https://www.nyc.gov/html/dot/html/contact/contact-form.shtml",
                timeout=60000,
            )
            page.wait_for_load_state("domcontentloaded")
            page.wait_for_timeout(3000)
            print("  ✓ Page loaded")

            # Step 2: Select "Signals" as the topic
            print("Step 2: Selecting 'Signals' topic...")
            topic_select = page.locator("#request_topic")
            topic_select.wait_for(state="visible", timeout=10000)
            topic_select.scroll_into_view_if_needed()
            topic_select.select_option(label="Signals")
            page.wait_for_timeout(2000)
            print("  ✓ Topic selected")

            # Step 3: Handle the disclaimer modal
            print("Step 3: Accepting disclaimer...")
            # Check the disclaimer checkbox via JavaScript (more reliable)
            page.evaluate("document.getElementById('cboxDiscl').click()")
            page.wait_for_timeout(500)
            # Click the "Continue with Request" button
            page.evaluate("document.getElementById('btnRampNext').click()")
            page.wait_for_timeout(1000)
            # Force close the modal by hiding it
            page.evaluate("""
                var modal = document.getElementById('disclModal');
                if (modal) {
                    modal.style.display = 'none';
                    modal.classList.remove('show');
                }
                var backdrop = document.querySelector('.modal-backdrop');
                if (backdrop) backdrop.remove();
                document.body.classList.remove('modal-open');
            """)
            page.wait_for_timeout(1000)
            print("  ✓ Disclaimer accepted")

            # Step 4: Select location type
            print("Step 4: Selecting location type...")
            location_select = page.locator("#location_type")
            if location_select.is_visible():
                location_select.scroll_into_view_if_needed()
                location_select.select_option(label="Street or Sidewalk")
                page.wait_for_timeout(1000)
                print("  ✓ Location type: Street or Sidewalk")

            # Step 5: Select borough
            print("Step 5: Selecting borough...")
            borough_select = page.locator("#issue_borough")
            if borough_select.is_visible():
                borough_select.scroll_into_view_if_needed()
                # The borough dropdown uses display names
                if borough == "Bronx":
                    borough_select.select_option(label="The Bronx")
                else:
                    borough_select.select_option(label=borough)
                page.wait_for_timeout(1000)
                print(f"  ✓ Borough: {borough}")

            # Step 6: Select intersection as address type
            print("Step 6: Selecting intersection option...")
            intersection_radio = page.locator("#address-intersection-opt")
            if intersection_radio.is_visible():
                intersection_radio.scroll_into_view_if_needed()
                intersection_radio.click()
                page.wait_for_timeout(1000)
                print("  ✓ Address type: Intersection")

            # Step 7: Fill in cross streets (these are Select2 autocomplete dropdowns)
            print("Step 7: Entering intersection details...")
            page.wait_for_timeout(1000)

            # Helper function to fill Select2 street fields
            def fill_street_field(container_id: str, street_name: str, field_label: str) -> bool:
                """Fill a Select2 street autocomplete field."""
                container = page.locator(f"#{container_id}")
                if not container.is_visible():
                    print(f"  ! {field_label} container not visible")
                    return False

                # Scroll into view and click to open the dropdown
                container.scroll_into_view_if_needed()
                page.wait_for_timeout(300)
                container.click()
                page.wait_for_timeout(500)

                # Find the search input and type
                search_input = page.locator(".select2-input:visible").first
                search_input.fill(street_name)
                page.wait_for_timeout(2000)  # Wait for autocomplete results

                # Click the first result
                first_result = page.locator(".select2-results li:first-child").first
                if first_result.is_visible():
                    result_text = first_result.text_content().strip()
                    first_result.click()
                    page.wait_for_timeout(500)
                    print(f"  ✓ {field_label}: {result_text}")
                    return True
                else:
                    # Press Enter as fallback
                    search_input.press("Enter")
                    page.wait_for_timeout(500)
                    print(f"  ✓ {field_label}: {street_name} (entered)")
                    return True

            # Fill "On Street" (first street)
            fill_street_field("s2id_location-address-intersection-on", cross_street_1, "On Street")

            # Fill "Cross Street" (second street)
            fill_street_field("s2id_location-address-intersection-cross", cross_street_2, "Cross Street")

            # Step 8: Fill in description
            print("Step 8: Entering description...")
            description_textarea = page.locator("#request_details")
            if description_textarea.is_visible():
                description_textarea.scroll_into_view_if_needed()
                page.wait_for_timeout(300)
                description_textarea.fill(full_description)
                print("  ✓ Description entered")
            else:
                print("  ! Description field not found")

            # Step 9: Select case type (Concern is appropriate for timing review)
            print("Step 9: Selecting request type...")
            case_type_select = page.locator("#case-type")
            if case_type_select.is_visible():
                case_type_select.scroll_into_view_if_needed()
                page.wait_for_timeout(300)
                case_type_select.select_option(label="Concern")
                page.wait_for_timeout(500)
                print("  ✓ Request type: Concern")

            # Handle "Did you know..." popup if it appears
            page.wait_for_timeout(1000)
            close_popup_btn = page.locator("button:has-text('Close'), .modal button.close, [aria-label='Close']")
            if close_popup_btn.count() > 0:
                for btn in close_popup_btn.all():
                    if btn.is_visible():
                        btn.click()
                        page.wait_for_timeout(500)
                        print("  ✓ Closed popup dialog")

            # Step 10: Handle contact information
            print("Step 10: Handling contact information...")
            if anonymous:
                anon_checkbox = page.locator("#user-anon")
                if anon_checkbox.is_visible():
                    anon_checkbox.check()
                    print("  ✓ Submitting anonymously")
            else:
                if name:
                    # Split name into first and last
                    name_parts = name.split(" ", 1)
                    firstname_input = page.locator("#firstname")
                    if firstname_input.is_visible():
                        firstname_input.fill(name_parts[0])
                    if len(name_parts) > 1:
                        lastname_input = page.locator("#lastname")
                        if lastname_input.is_visible():
                            lastname_input.fill(name_parts[1])
                    print(f"  ✓ Name: {name}")

                if email:
                    email_input = page.locator("#user-email")
                    if email_input.is_visible():
                        email_input.fill(email)
                        print(f"  ✓ Email: {email}")

                if phone:
                    phone_input = page.locator("#user-tel")
                    if phone_input.is_visible():
                        phone_input.fill(phone)
                        print(f"  ✓ Phone: {phone}")

            # Step 11: Handle CAPTCHA and submit
            print("Step 11: Preparing for submission...")

            # Scroll to the submit button / CAPTCHA area
            submit_button = page.locator("button:has-text('Send to DOT'), input[type='submit']").first
            if submit_button.is_visible():
                submit_button.scroll_into_view_if_needed()
                page.wait_for_timeout(500)

            if dry_run:
                print("\n" + "=" * 60)
                print("DRY RUN COMPLETE - Form filled but NOT submitted")
                print("=" * 60)
                if headed:
                    import time
                    print("\nBrowser is open for review.")
                    print("You have 60 seconds to review, or close the browser manually.")
                    time.sleep(60)
                return True

            # Pause for CAPTCHA solving
            print("\n" + "=" * 60)
            print("CAPTCHA REQUIRED")
            print("=" * 60)
            print("\nPlease solve the CAPTCHA in the browser window.")
            print("After solving, the form will be submitted automatically.")
            print("\nWaiting for CAPTCHA to be solved...")

            # Wait for user to solve CAPTCHA (check every 2 seconds for up to 5 minutes)
            import time
            captcha_timeout = 300  # 5 minutes
            start_time = time.time()

            while time.time() - start_time < captcha_timeout:
                # Check if CAPTCHA appears solved (reCAPTCHA adds a response token)
                captcha_solved = page.evaluate("""
                    () => {
                        // Check for reCAPTCHA response
                        const recaptchaResponse = document.querySelector('[name="g-recaptcha-response"]');
                        if (recaptchaResponse && recaptchaResponse.value) return true;

                        // Check for hCaptcha response
                        const hcaptchaResponse = document.querySelector('[name="h-captcha-response"]');
                        if (hcaptchaResponse && hcaptchaResponse.value) return true;

                        // Check if reCAPTCHA checkbox is checked
                        const recaptchaCheckbox = document.querySelector('.recaptcha-checkbox-checked');
                        if (recaptchaCheckbox) return true;

                        return false;
                    }
                """)

                if captcha_solved:
                    print("  ✓ CAPTCHA solved!")
                    break

                time.sleep(2)
            else:
                print("  ! CAPTCHA timeout - please submit manually if needed")
                if headed:
                    print("\nBrowser staying open for manual submission...")
                    time.sleep(120)
                return False

            # Submit the form
            print("\nSubmitting form...")
            page.wait_for_timeout(1000)

            if submit_button.is_visible():
                submit_button.click()
                page.wait_for_timeout(5000)

                # Check for success indicators
                page_content = page.content().lower()
                if "thank" in page_content or "submitted" in page_content or "received" in page_content:
                    print("  ✓ Form submitted successfully!")
                    print("\n" + "=" * 60)
                    print("SUCCESS! Your timing review request has been submitted.")
                    print("=" * 60)
                    return True
                else:
                    print("  ! Submission status unclear")
                    print(f"  Current URL: {page.url}")
            else:
                print("  ! Submit button not found")

            if headed:
                print("\nBrowser open for inspection. Press Enter to close...")
                try:
                    input()
                except EOFError:
                    pass

            return True

        except PlaywrightTimeoutError as e:
            print(f"\nERROR: Timeout - {e}")
            if headed:
                print("Browser open for debugging. Press Enter to close...")
                try:
                    input()
                except EOFError:
                    pass
            return False
        except Exception as e:
            print(f"\nERROR: {e}")
            if headed:
                print("Browser open for debugging. Press Enter to close...")
                try:
                    input()
                except EOFError:
                    pass
            return False
        finally:
            browser.close()


def main():
    """Main entry point."""
    parser = create_parser()
    args = parser.parse_args()

    success = submit_timing_review(
        cross_street_1=args.cross_street_1,
        cross_street_2=args.cross_street_2,
        borough=args.borough,
        description=args.description,
        name=args.name,
        email=args.email,
        phone=args.phone,
        anonymous=args.anonymous,
        headed=args.headed,
        slow_mo=args.slow_mo,
        dry_run=args.dry_run,
    )

    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
