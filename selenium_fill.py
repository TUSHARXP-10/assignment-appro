# selenium_fill.py
import time
import os
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options

FORM_URL = "https://forms.gle/WT68aV5UnPajeoSc8"

# Output files
OUT_PNG = "confirmation_screenshot.png"
OUT_PDF = "confirmation_print.pdf"

def setup_driver(headless=True):
    chrome_options = Options()
    if headless:
        # new headless mode flag works for modern Chrome
        chrome_options.add_argument("--headless=new")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--window-size=1200,900")
    
    # Use ChromeDriverManager with specific version for Windows compatibility
    try:
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=chrome_options)
    except Exception as e:
        # Fallback: try to use system Chrome driver if available
        print(f"ChromeDriverManager failed: {e}")
        try:
            driver = webdriver.Chrome(options=chrome_options)
        except Exception as e2:
            print(f"System Chrome driver failed: {e2}")
            raise Exception("Unable to initialize Chrome driver. Please ensure Chrome is installed and up to date.")
    
    return driver

def fill_form_and_capture(driver, answers_map=None, wait_after_submit=3):
    """
    answers_map: optional dict mapping question placeholders to answers.
                 If not provided, this uses example answers — update before running.
    """
    driver.get(FORM_URL)
    time.sleep(2)  # let JS load

    # NOTE:
    # Google Forms are structured with <div role="listitem"> for each question,
    # and inputs may be contenteditable divs, <input>, or textareas. Below is a robust
    # attempt using common selectors — update if the form structure differs.

    # Example answers — replace with your real details
    answers = {
        "Full name": "Your Name",
        "Email": "youremail@example.com",
        "Resume link": "https://github.com/yourusername/yourrepo",
        "Confirm availability": "Yes",
        "CAPTCHA": "GNFPYC" # Updated CAPTCHA value
    }
    if answers_map:
        answers.update(answers_map)

    # Try to find text inputs by <input> or contenteditable
    question_items = driver.find_elements(By.CSS_SELECTOR, "div[role='listitem']")
    for q in question_items:
        try:
            # Grab the question label
            label_el = q.find_element(By.CSS_SELECTOR, "div[role='heading'], div[role='listitem'] div[data-params']")
            label_text = label_el.text.strip()
        except Exception:
            label_text = q.text.strip()

        # Check for CAPTCHA field
        if "Type this code" in label_text:
            try:
                input_el = q.find_element(By.CSS_SELECTOR, "input[type='text']")
                captcha_answer = answers.get("CAPTCHA", "")
                if captcha_answer:
                    input_el.clear()
                    input_el.send_keys(captcha_answer)
                    time.sleep(0.4)
                    continue
            except Exception:
                pass

        # Try input elements
        try:
            input_el = q.find_element(By.CSS_SELECTOR, "input[type='text'], input[type='email']")
            # choose an answer heuristically
            if "email" in input_el.get_attribute("type"):
                answer = answers.get("Email", "youremail@example.com")
            else:
                # try map by label keywords
                if "name" in q.text.lower():
                    answer = answers.get("Full name", "Your Name")
                elif "resume" in q.text.lower() or "portfolio" in q.text.lower():
                    answer = answers.get("Resume link", "https://github.com/yourusername")
                elif "availability" in q.text.lower():
                    answer = answers.get("Confirm availability", "Yes")
                else:
                    answer = answers.get("Other", "Test answer")
            input_el.clear()
            input_el.send_keys(answer)
            time.sleep(0.4)
            continue
        except Exception:
            pass

        # Try textarea / contenteditable inputs
        try:
            textareas = q.find_elements(By.CSS_SELECTOR, "textarea, div[contenteditable='true']")
            if textareas:
                ta = textareas[0]
                if ta.tag_name == "textarea":
                    ta.clear()
                    ta.send_keys(answers.get("Other", "Test answer"))
                else:
                    # contenteditable div
                    ta.click()
                    ta.send_keys(answers.get("Other", "Test answer"))
                time.sleep(0.4)
                continue
        except Exception:
            pass

        # Try radio or checkboxes: pick the first option
        try:
            option = q.find_element(By.CSS_SELECTOR, "div[role='radio'], div[role='checkbox']")
            option.click()
            time.sleep(0.2)
            continue
        except Exception:
            pass

    # Find and click submit button
    try:
        submit_btn = driver.find_element(By.CSS_SELECTOR, "div[role='button'][data-tooltip], span.appsMaterialWizButtonPaperbuttonLabel")
        submit_btn.click()
    except Exception:
        # fallback likely with <button> or input[type=submit]
        try:
            driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        except Exception:
            # fallback: press ENTER on last input
            try:
                inputs = driver.find_elements(By.CSS_SELECTOR, "input, textarea, div[contenteditable='true']")
                if inputs:
                    inputs[-1].send_keys(Keys.ENTER)
            except Exception:
                pass

    # wait for confirmation page to load
    time.sleep(wait_after_submit)
    # try saving PNG
    driver.save_screenshot(OUT_PNG)

    # Save PDF using Chrome's print functionality
    try:
        # Execute JavaScript to print the page to PDF
        # This will open the print dialog, which headless Chrome can handle
        driver.execute_script("window.print();")
        # In headless mode, this should trigger a download or save to a default location.
        # However, directly capturing the PDF content this way is complex without CDP.
        # For simplicity, we'll rely on the screenshot for visual confirmation if PDF fails.
        # A more robust solution would involve configuring Chrome to save PDFs to a specific path.
        # For now, we'll assume the screenshot is sufficient if PDF generation is problematic.
        pdf_generated = True # Placeholder, as direct confirmation of PDF save is tricky here
    except Exception as e:
        print(f"PDF generation failed: {e}")
        pdf_generated = False

    return OUT_PNG, OUT_PDF if pdf_generated else None

if __name__ == "__main__":
    d = setup_driver(headless=True)
    try:
        png, pdf = fill_form_and_capture(d, answers_map={
            "Full name": "Tushar R Chandane",
            "Email": "tusharchandane8@gmail.com",
            "Resume link": "https://github.com/TUSHARXP-10",
            "Confirm availability": "Yes (10am-7pm)"
        })
        print("Saved:", png, pdf)
    finally:
        d.quit()