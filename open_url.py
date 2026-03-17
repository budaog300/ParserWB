from selenium import webdriver
from selenium.webdriver.chrome.options import Options


if __name__ == "__main__":
    options = Options()
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
    options.add_argument("--window-size=1920,1080")
    options.add_experimental_option("detach", True)
    driver = webdriver.Chrome(options=options)
    url = "https://www.wildberries.ru/catalog/245472202/detail.aspx"
    driver.get(url)