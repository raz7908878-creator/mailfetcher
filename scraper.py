import os
import shutil
import time
import re
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

def get_latest_code_selenium(url: str) -> str:
    """
    Launches a headless Chrome browser, navigates to the URL,
    and extracts the verification code.
    """
    chrome_options = Options()
    # chrome_options.add_argument("--headless") # Comment out for debugging if needed
    # chrome_options.add_argument("--headless=new") 
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    # TMailor/Cloudflare might block headless. 
    # If blocked, we might need undetected-chromedriver, but let's try standard first.
    
    driver = None
    try:


        driver_path = ChromeDriverManager().install()
        # Fix for potential windows path issue where it points to a text file
        folder = os.path.dirname(driver_path)
        executable_path = os.path.join(folder, "chromedriver.exe")
        if not os.path.exists(executable_path):
            # Sometimes it's nested differently or the metadata is wrong
            # Let's search for it
            found = False
            for root, dirs, files in os.walk(folder):
                if "chromedriver.exe" in files:
                    executable_path = os.path.join(root, "chromedriver.exe")
                    found = True
                    break
            if not found:
                 # Fallback: try to just use the returned path if it looks like an exe (it didn't above)
                 executable_path = driver_path

        print(f"DEBUG: Using driver path: {executable_path}")
        service = Service(executable_path)
        driver = webdriver.Chrome(service=service, options=chrome_options)
        
        print(f"Navigating to: {url}")
        driver.get(url)
        
        # Wait for potential email content
        # TMailor interface:
        # If the link opens the box, we might see the email directly or a list.
        
        # Check for TMailor Firewall "Confirm" button
        try:
            firewall_btn = driver.find_elements(By.CSS_SELECTOR, "#inboxs-block-firewall a.tm-btn")
            if firewall_btn:
                print("Firewall detected! Clicking 'Confirm'...")
                firewall_btn[0].click()
                time.sleep(5) # Wait for reload
        except Exception as e:
            print(f"Firewall check ignored: {e}")

        # Wait for the email list to be visible. 
        # TMailor structure: <ul id="inboxs"> ... </ul>
        print("Waiting for email list to load...")
        wait = WebDriverWait(driver, 30)
        
        # Look for the email list
        try:
             # Wait for the UL to be present
             wait.until(EC.presence_of_element_located((By.ID, "inboxs")))
        except:
             print("Timeout waiting for #inboxs container.")

        print("Looking for email item...")
        for attempt in range(5):
            try:
                # Specific selector based on user HTML
                # ul#inboxs > li.templatefix > ... > a.temp-subject
                # We target the subject link or the sender link
                items = driver.find_elements(By.CSS_SELECTOR, "ul#inboxs li[data-uuid] a.temp-subject, ul#inboxs li.templatefix a")
                
                if not items:
                    print(f"No email items found (Attempt {attempt+1}), waiting...")
                    # Refreshing might be needed if it doesn't auto-update? 
                    # TMailor usually auto-updates, but we can verify.
                    time.sleep(3)
                    continue

                email_link = items[0]
                print(f"Found email link: {email_link.text[:30]}...")
                
                # JS Click to be safe
                driver.execute_script("arguments[0].click();", email_link)
                
                print("Clicked the email link. Waiting for content to load...")
                time.sleep(5) 
                break
            except Exception as e:
                print(f"Attempt {attempt+1} failed ({type(e).__name__}): {e}")
                time.sleep(2)
        else:
             print("Could not click email element after retries.")

        # Check main body for code
        body_text = driver.find_element(By.TAG_NAME, "body").text
        print("Page text content length:", len(body_text))
        
        # Look for code
        matches = re.findall(r'\b\d{4,8}\b', body_text)
        
        if matches:
            # Filter simple logic: return the one that looks most like a code?
            # Or formatted like "Code: 123445"
            return matches[0]
        
        return "No code found in the page text."

    except Exception as e:
        print(f"Error: {e}")
        return f"Error: {e}"
    finally:
        if driver:
            driver.quit()

if __name__ == "__main__":
    import sys
    url = sys.argv[1] if len(sys.argv) > 1 else ""
    if url:
        print(get_latest_code_selenium(url))
