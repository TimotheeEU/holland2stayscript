import re
import time
import datetime
import pywhatkit as kit
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

def get_availability_text():
    options = webdriver.ChromeOptions()
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")

    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

    try:
        driver.get("https://holland2stay.com/residences?city%5Bfilter%5D=Arnhem%2C320&page=1")
        time.sleep(5)  # Allow page to load

        # Step 1: Click the "Filter" button to reveal options
        try:
            filter_button = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.ID, "filterShow"))
            )
            filter_button.click()
            print("✅ Filter button clicked!")
            time.sleep(5)  # Increased wait time for filter to load
        except Exception as e:
            print("⚠️ Could not click filter button:", e)

        # Step 2: Wait until the filter menu is fully visible
        try:
            WebDriverWait(driver, 15).until(
                EC.presence_of_element_located((By.CLASS_NAME, "filter_menu"))
            )
            print("✅ Filter menu is fully loaded!")
        except Exception as e:
            print("⚠️ Filter menu did not load:", e)

        # Step 3: Find and extract the correct "Available to book" label
        try:
            availability_label = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.XPATH, "//label[contains(text(), 'Available to book')]"))
            )

            # Extract text using multiple methods
            label_text = availability_label.text.strip()

            if not label_text:
                label_text = availability_label.get_attribute("innerText").strip()

            if not label_text:
                # Use JavaScript if all else fails
                label_text = driver.execute_script("return arguments[0].innerText;", availability_label).strip()

            print("✅ Found label:", label_text)

            # Debugging: Print full page source if label is missing
            if not label_text:
                with open("debug_page_source.html", "w", encoding="utf-8") as f:
                    f.write(driver.page_source)
                print("⚠️ Saved full page source for debugging.")

            # Ensure we only return labels with numbers (e.g., "Available to book (4)")
            match = re.search(r"Available to book \((\d+)\)", label_text)
            if match:
                return label_text  # Correct format found
            else:
                current_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                print(f"⚠️ No availability number found at {current_time}. Ignoring...")
                return None  # Ignore if no number is present

        except Exception as e:
            print("❌ 'Available to book' label not found. Error:", e)
            return None

    except Exception as e:
        print("❌ Error fetching availability:", e)
        driver.save_screenshot("debug_screenshot.png")  # Save screenshot for debugging
        return None

    finally:
        driver.quit()


def send_whatsapp_message(message):
    phone_number = ""  # Replace with your phone number
    print(f"📤 Sending WhatsApp message: {message}")
    
    try:
        kit.sendwhatmsg_instantly(phone_number, message, 15, True, 5)
        print("✅ WhatsApp message sent!")
    except Exception as e:
        print("❌ Error sending WhatsApp message:", e)


# **Monitoring for Availability Changes**
previous_text = ""
while True:
    current_text = get_availability_text()
    
    if current_text and current_text != previous_text:
        print("🚀 Change detected! Sending WhatsApp message...")
        send_whatsapp_message(f"Availability changed: {current_text}")
        previous_text = current_text

    time.sleep(300)  # Check every 5 minutes
