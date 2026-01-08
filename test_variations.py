#!/usr/bin/env python3
"""Test the form with various input combinations and verify with screenshots."""

import os
import shutil
from pathlib import Path
from playwright.sync_api import sync_playwright

# Test cases: (cross_street_1, cross_street_2, borough, description, name, email)
TEST_CASES = [
    # 1. Manhattan - named streets
    ("Broadway", "WEST 42", "Manhattan", "Pedestrians need more crossing time", "Jeff Novich", "jeffnovich@gmail.com"),

    # 2. Brooklyn - numbered streets
    ("Flatbush", "ATLANTIC", "Brooklyn", "Signal timing too short during rush hour", "Jane Doe", "jane@example.com"),

    # 3. Queens - avenue style
    ("Queens Blvd", "ROOSEVELT", "Queens", "Left turn signal needed", "John Smith", "john@example.com"),

    # 4. Bronx - grand concourse area
    ("Grand Concourse", "FORDHAM", "Bronx", "Timing review for pedestrian safety", "Maria Garcia", "maria@example.com"),

    # 5. Staten Island
    ("Victory Blvd", "FOREST", "Staten Island", "Light cycles are inconsistent", "Bob Wilson", "bob@example.com"),

    # 6. Manhattan - different area
    ("Lexington", "EAST 86", "Manhattan", "Senior citizens need more time to cross", "Alice Johnson", "alice@example.com"),

    # 7. Brooklyn - Williamsburg
    ("Bedford", "NORTH 7", "Brooklyn", "Dangerous intersection timing", "Chris Lee", "chris@example.com"),

    # 8. Queens - Flushing
    ("Main", "NORTHERN", "Queens", "School zone timing adjustment needed", "David Kim", "david@example.com"),

    # 9. Manhattan - downtown
    ("Church", "CHAMBERS", "Manhattan", "Rush hour signal optimization", "Emily Brown", "emily@example.com"),

    # 10. Brooklyn - downtown
    ("Court", "MONTAGUE", "Brooklyn", "Pedestrian countdown too short", "Frank Miller", "frank@example.com"),
]


def run_test_case(p, test_num, cross_street_1, cross_street_2, borough, description, name, email, screenshots_dir):
    """Run a single test case and capture verification screenshots."""

    print(f"\n{'='*60}")
    print(f"TEST CASE {test_num}: {cross_street_1} & {cross_street_2}, {borough}")
    print(f"{'='*60}")

    browser = p.chromium.launch(headless=True)  # Headless for speed
    context = browser.new_context()
    page = context.new_page()

    errors = []

    try:
        # Navigate
        page.goto("https://www.nyc.gov/html/dot/html/contact/contact-form.shtml", timeout=60000)
        page.wait_for_load_state("domcontentloaded")
        page.wait_for_timeout(3000)
        print("  ✓ Page loaded")

        # Select Signals topic
        topic_select = page.locator("#request_topic")
        topic_select.select_option(label="Signals")
        page.wait_for_timeout(2000)
        print("  ✓ Topic selected")

        # Handle modal
        page.evaluate("document.getElementById('cboxDiscl').click()")
        page.wait_for_timeout(500)
        page.evaluate("document.getElementById('btnRampNext').click()")
        page.wait_for_timeout(1000)
        page.evaluate("""
            var modal = document.getElementById('disclModal');
            if (modal) { modal.style.display = 'none'; modal.classList.remove('show'); }
            var backdrop = document.querySelector('.modal-backdrop');
            if (backdrop) backdrop.remove();
            document.body.classList.remove('modal-open');
        """)
        page.wait_for_timeout(1000)
        print("  ✓ Disclaimer handled")

        # Select location type
        page.locator("#location_type").select_option(label="Street or Sidewalk")
        page.wait_for_timeout(1000)
        print("  ✓ Location type selected")

        # Select borough
        borough_label = "The Bronx" if borough == "Bronx" else borough
        page.locator("#issue_borough").select_option(label=borough_label)
        page.wait_for_timeout(1000)
        print(f"  ✓ Borough selected: {borough}")

        # Select intersection
        page.locator("#address-intersection-opt").click()
        page.wait_for_timeout(1000)
        print("  ✓ Intersection option selected")

        # Fill On Street
        on_street_container = page.locator("#s2id_location-address-intersection-on")
        on_street_container.click()
        page.wait_for_timeout(500)
        search_input = page.locator(".select2-input:visible").first
        search_input.fill(cross_street_1)
        page.wait_for_timeout(2500)

        first_result = page.locator(".select2-results li:first-child").first
        if first_result.is_visible():
            on_street_result = first_result.text_content().strip()
            first_result.click()
            page.wait_for_timeout(500)
            print(f"  ✓ On Street: {on_street_result}")
        else:
            errors.append(f"No results for On Street: {cross_street_1}")
            print(f"  ✗ No results for On Street: {cross_street_1}")

        # Fill Cross Street
        cross_street_container = page.locator("#s2id_location-address-intersection-cross")
        cross_street_container.click()
        page.wait_for_timeout(500)
        search_input2 = page.locator(".select2-input:visible").first
        search_input2.fill(cross_street_2)
        page.wait_for_timeout(2500)

        first_result2 = page.locator(".select2-results li:first-child").first
        if first_result2.is_visible():
            cross_street_result = first_result2.text_content().strip()
            first_result2.click()
            page.wait_for_timeout(500)
            print(f"  ✓ Cross Street: {cross_street_result}")
        else:
            errors.append(f"No results for Cross Street: {cross_street_2}")
            print(f"  ✗ No results for Cross Street: {cross_street_2}")

        # Screenshot after streets filled
        page.screenshot(path=f"{screenshots_dir}/test{test_num:02d}_streets.png")

        # Fill description
        full_description = f"Signal Timing Review Request\n\nIntersection: {cross_street_1} & {cross_street_2}, {borough}\n\n{description}"
        description_textarea = page.locator("#request_details")
        description_textarea.fill(full_description)
        page.wait_for_timeout(500)
        print("  ✓ Description filled")

        # Select case type
        page.locator("#case-type").select_option(label="Concern")
        page.wait_for_timeout(500)
        print("  ✓ Case type selected")

        # Handle popup
        page.wait_for_timeout(1000)
        close_popup_btn = page.locator("button:has-text('Close')")
        if close_popup_btn.count() > 0:
            for btn in close_popup_btn.all():
                if btn.is_visible():
                    btn.click()
                    page.wait_for_timeout(500)
                    print("  ✓ Popup closed")
                    break

        # Fill contact info
        page.locator("#firstname").fill(name.split()[0])
        if len(name.split()) > 1:
            page.locator("#lastname").fill(name.split()[1])
        page.locator("#user-email").fill(email)
        page.wait_for_timeout(500)
        print(f"  ✓ Contact info: {name}, {email}")

        # Scroll to show form completion
        submit_button = page.locator("button:has-text('Send to DOT')").first
        submit_button.scroll_into_view_if_needed()
        page.wait_for_timeout(500)

        # Final screenshot
        page.screenshot(path=f"{screenshots_dir}/test{test_num:02d}_final.png", full_page=True)
        print(f"  ✓ Screenshots saved")

        # Verify values in the form
        on_street_value = page.locator("#s2id_location-address-intersection-on .select2-chosen").text_content()
        cross_street_value = page.locator("#s2id_location-address-intersection-cross .select2-chosen").text_content()
        description_value = page.locator("#request_details").input_value()
        firstname_value = page.locator("#firstname").input_value()
        lastname_value = page.locator("#lastname").input_value()
        email_value = page.locator("#user-email").input_value()

        print(f"\n  VERIFICATION:")
        print(f"    On Street: '{on_street_value}'")
        print(f"    Cross Street: '{cross_street_value}'")
        print(f"    First Name: '{firstname_value}'")
        print(f"    Last Name: '{lastname_value}'")
        print(f"    Email: '{email_value}'")

        # Check for issues
        if not on_street_value or on_street_value == "Intersection On Street: Please enter 3 or more characters":
            errors.append("On Street not filled")
        if not cross_street_value or cross_street_value == "Intersection Cross Street: Please enter 3 or more characters":
            errors.append("Cross Street not filled")
        if not description_value:
            errors.append("Description not filled")
        if firstname_value != name.split()[0]:
            errors.append(f"First name mismatch: expected '{name.split()[0]}', got '{firstname_value}'")
        if email_value != email:
            errors.append(f"Email mismatch: expected '{email}', got '{email_value}'")

        if errors:
            print(f"\n  ✗ ERRORS: {errors}")
            return False, errors
        else:
            print(f"\n  ✓ TEST PASSED")
            return True, []

    except Exception as e:
        print(f"\n  ✗ EXCEPTION: {e}")
        page.screenshot(path=f"{screenshots_dir}/test{test_num:02d}_error.png", full_page=True)
        return False, [str(e)]
    finally:
        browser.close()


def main():
    # Setup
    screenshots_dir = Path("./test_screenshots")
    if screenshots_dir.exists():
        shutil.rmtree(screenshots_dir)
    screenshots_dir.mkdir()

    print("=" * 60)
    print("RUNNING 10 TEST CASES")
    print("=" * 60)

    results = []

    with sync_playwright() as p:
        for i, test_case in enumerate(TEST_CASES, 1):
            success, errors = run_test_case(p, i, *test_case, screenshots_dir)
            results.append((i, test_case, success, errors))

    # Summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)

    passed = sum(1 for r in results if r[2])
    failed = len(results) - passed

    print(f"\nPassed: {passed}/10")
    print(f"Failed: {failed}/10")

    if failed > 0:
        print("\nFailed tests:")
        for test_num, test_case, success, errors in results:
            if not success:
                print(f"  Test {test_num}: {test_case[0]} & {test_case[1]}, {test_case[2]}")
                for error in errors:
                    print(f"    - {error}")

    print(f"\nScreenshots saved in: {screenshots_dir.absolute()}")

    return passed == len(results)


if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
