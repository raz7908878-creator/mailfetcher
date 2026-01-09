
import os
import shutil
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.options import Options

def test_driver():
    print("Cleaning up old drivers...")
    # Attempt to clear known paths
    cache_path = os.path.join(os.path.expanduser("~"), ".wdm")
    if os.path.exists(cache_path):
        try:
            shutil.rmtree(cache_path)
            print("Cleared .wdm cache")
        except Exception as e:
            print(f"Could not clear cache: {e}")

    print("Installing driver...")
    path = ChromeDriverManager().install()
    print(f"Driver installed at: {path}")
    
    # Check if file exists and is executable
    print(f"File exists: {os.path.exists(path)}")
    print(f"File size: {os.path.getsize(path)}")
    
    options = Options()
    options.add_argument("--headless=new")
    
    print("Starting driver...")
    service = Service(path)
    try:
        driver = webdriver.Chrome(service=service, options=options)
        driver.get("https://google.com")
        print("Success! Title:", driver.title)
        driver.quit()
    except Exception as e:
        print(f"FAILED: {e}")

if __name__ == "__main__":
    test_driver()
