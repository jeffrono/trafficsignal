#!/usr/bin/env python3
"""Record a demo video of the timing review submission process."""

import shutil
from pathlib import Path
from playwright.sync_api import sync_playwright

# Import the main submission function logic
from submit_timing_review import (
    VALID_BOROUGHS,
)


def record_demo():
    """Record a demo of the form submission process."""

    print("Recording demo video...")
    print()

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False, slow_mo=600)

        # Create context with video recording
        context = browser.new_context(
            record_video_dir="./video_temp",
            record_video_size={"width": 1280, "height": 720}
        )

        page = context.new_page()

        # Demo parameters
        cross_street_1 = "Broadway"
        cross_street_2 = "WEST 42"
        borough = "Manhattan"
        description = "Light cycles too short for pedestrians"
        name = "Jeff Novich"
        email = "jeffnovich@gmail.com"

        full_description = f"""Signal Timing Review Request

Intersection: {cross_street_1} & {cross_street_2}, {borough}

I am requesting a review of the traffic signal timing at this intersection.

Additional details:
{description}"""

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

            # Step 7: Fill in cross streets
            print("Step 7: Entering intersection details...")
            page.wait_for_timeout(1000)

            # Fill On Street
            on_street_container = page.locator("#s2id_location-address-intersection-on")
            on_street_container.scroll_into_view_if_needed()
            page.wait_for_timeout(300)
            on_street_container.click()
            page.wait_for_timeout(500)
            search_input = page.locator(".select2-input:visible").first
            search_input.fill(cross_street_1)
            page.wait_for_timeout(2000)
            first_result = page.locator(".select2-results li:first-child").first
            if first_result.is_visible():
                result_text = first_result.text_content().strip()
                first_result.click()
                page.wait_for_timeout(500)
                print(f"  ✓ On Street: {result_text}")

            # Fill Cross Street
            cross_street_container = page.locator("#s2id_location-address-intersection-cross")
            cross_street_container.scroll_into_view_if_needed()
            page.wait_for_timeout(300)
            cross_street_container.click()
            page.wait_for_timeout(500)
            search_input2 = page.locator(".select2-input:visible").first
            search_input2.fill(cross_street_2)
            page.wait_for_timeout(2000)
            first_result2 = page.locator(".select2-results li:first-child").first
            if first_result2.is_visible():
                result_text2 = first_result2.text_content().strip()
                first_result2.click()
                page.wait_for_timeout(500)
                print(f"  ✓ Cross Street: {result_text2}")

            # Step 8: Fill in description
            print("Step 8: Entering description...")
            description_textarea = page.locator("#request_details")
            if description_textarea.is_visible():
                description_textarea.scroll_into_view_if_needed()
                page.wait_for_timeout(300)
                description_textarea.fill(full_description)
                print("  ✓ Description entered")

            # Step 9: Select case type
            print("Step 9: Selecting request type...")
            case_type_select = page.locator("#case-type")
            if case_type_select.is_visible():
                case_type_select.scroll_into_view_if_needed()
                page.wait_for_timeout(300)
                case_type_select.select_option(label="Concern")
                page.wait_for_timeout(500)
                print("  ✓ Request type: Concern")

            # Handle popup if it appears
            page.wait_for_timeout(1000)
            close_popup_btn = page.locator("button:has-text('Close'), .modal button.close, [aria-label='Close']")
            if close_popup_btn.count() > 0:
                for btn in close_popup_btn.all():
                    if btn.is_visible():
                        btn.click()
                        page.wait_for_timeout(500)
                        print("  ✓ Closed popup dialog")

            # Step 10: Fill contact info
            print("Step 10: Filling contact information...")

            # First name
            firstname_input = page.locator("#firstname")
            if firstname_input.is_visible():
                firstname_input.scroll_into_view_if_needed()
                firstname_input.fill("Jeff")
                page.wait_for_timeout(300)

            # Last name
            lastname_input = page.locator("#lastname")
            if lastname_input.is_visible():
                lastname_input.fill("Novich")
                page.wait_for_timeout(300)
            print(f"  ✓ Name: {name}")

            # Email
            email_input = page.locator("#user-email")
            if email_input.is_visible():
                email_input.fill(email)
                page.wait_for_timeout(300)
                print(f"  ✓ Email: {email}")

            # Scroll to show submit button
            submit_button = page.locator("button:has-text('Send to DOT')").first
            if submit_button.is_visible():
                submit_button.scroll_into_view_if_needed()
                page.wait_for_timeout(1000)

            print("\n✓ Form complete! (Not submitting in demo)")

            # Hold on the final form for a few seconds
            page.wait_for_timeout(3000)

        finally:
            # Close context to finalize video
            context.close()
            browser.close()

        # Move video to final location
        video_temp = Path("./video_temp")
        if video_temp.exists():
            videos = list(video_temp.glob("*.webm"))
            if videos:
                # Playwright saves as webm, we'll keep it (or convert if ffmpeg available)
                source_video = videos[0]

                # Try to convert to mp4 using ffmpeg if available
                final_path = Path("./demo_recording.mp4")
                try:
                    import subprocess
                    result = subprocess.run(
                        ["ffmpeg", "-y", "-i", str(source_video), "-c:v", "libx264", "-preset", "fast", str(final_path)],
                        capture_output=True,
                        timeout=60
                    )
                    if result.returncode == 0:
                        print(f"\n✓ Video saved to: {final_path.absolute()}")
                    else:
                        # ffmpeg failed, save as webm
                        webm_path = Path("./demo_recording.webm")
                        shutil.copy(source_video, webm_path)
                        print(f"\n✓ Video saved to: {webm_path.absolute()} (webm format)")
                except (FileNotFoundError, subprocess.TimeoutExpired):
                    # ffmpeg not available, save as webm
                    webm_path = Path("./demo_recording.webm")
                    shutil.copy(source_video, webm_path)
                    print(f"\n✓ Video saved to: {webm_path.absolute()} (webm format)")
                    print("  (Install ffmpeg to convert to mp4)")

                # Clean up temp directory
                shutil.rmtree(video_temp)


if __name__ == "__main__":
    record_demo()
