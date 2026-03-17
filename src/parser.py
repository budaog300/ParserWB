from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from typing import Callable, Any, Optional
import json
import pprint


class Parser:
    def __init__(self, url: str):        
        options = Options()
        options.add_argument("--headless")
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
        options.add_argument("--window-size=1920,1080")
        self.driver = webdriver.Chrome(options=options)
        self.wait = WebDriverWait(self.driver, 10)
        self.articles_urls = self.get_articles(url)

    def close(self):
        self.driver.quit()

    @staticmethod
    def get_element(wait: WebDriverWait, condition: Callable, by: By, selector: str, default: Optional[str | list]=None, timeout: int=10):
        try:
            if isinstance(wait, WebDriverWait):
                element = wait.until(condition((by, selector)))
            else:
                element = WebDriverWait(wait, timeout).until(condition((by, selector)))
            return element if element else default
        except TimeoutException:
            print(f"Таймаут истек для элемента {selector}")
            return default
        except Exception as e:
            print(f"Ошибка ({selector}): {e}")
            return default

    def get_articles(self, url: str) -> list:
        self.driver.get(url)
        articles_urls = self.get_element(self.wait, EC.presence_of_all_elements_located, By.CLASS_NAME, "product-card__link", default=[])
        return list(map(lambda x: x.get_attribute("href"), articles_urls))
        
    def get_table_info(self, table: WebElement) -> json:        
        caption = self.get_element(table, EC.presence_of_element_located, By.CLASS_NAME, "caption--gsljv").text
        th_list = self.get_element(table, EC.presence_of_all_elements_located, By.CLASS_NAME, "cellWrapper--i4h93", default=[])       
        td_list = self.get_element(table, EC.presence_of_all_elements_located, By.CLASS_NAME, "mo-typography_color_primary", default=[])            
        data = {k.text: v.text for k, v in zip(th_list, td_list)}                
        return {caption: data}        
    
    def get_features_and_description(self) -> tuple[dict, str]:
        button = self.get_element(self.wait, EC.element_to_be_clickable, By.CLASS_NAME, "btnDetailText--nrkiv")
        button.click()
        info_tables = self.get_element(self.wait, EC.presence_of_all_elements_located, By.CLASS_NAME, "table--tSF0X", default=[])
        features = {}
        for table in info_tables:
            features.update(self.get_table_info(table))
        self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        description = self.get_element(self.wait, EC.presence_of_element_located, By.CLASS_NAME, "descriptionText--Jq9n2").text
        button_close = self.get_element(self.wait, EC.element_to_be_clickable, By.CLASS_NAME, "close--sxuWI")
        button_close.click()
        return features, description
    
    def get_images_urls(self) -> list:
        images_urls = []
        images = self.get_element(self.wait, EC.presence_of_all_elements_located, By.CLASS_NAME, "miniatureSlide--acvJc", default=[])
        for img in images:
            if img:
                img_element = self.get_element(img, EC.presence_of_element_located, By.TAG_NAME, "img")
                if img_element:
                    images_urls.append(img_element.get_attribute("src"))
        return images_urls
    
    def get_sizes(self):
        all_sizes = self.get_element(self.wait, EC.presence_of_all_elements_located, By.CLASS_NAME, "sizesListItem--QcbQx", default=[])
        return [self.get_element(size, EC.presence_of_element_located, By.CLASS_NAME, "sizesListSizeRu--JOvD3") for size in all_sizes if "sizeDisabled" not in size.get_attribute("class")]
    
    def get_ramaining_goods(self) -> int:
        good_amount = 0
        all_sizes = self.get_element(self.wait, EC.presence_of_all_elements_located, By.CLASS_NAME, "sizesListItem--QcbQx", default=[])
        size_indexes = [i for i, size in enumerate(all_sizes) if "sizeDisabled" not in size.get_attribute("class")]
        for i in size_indexes:
            try:                
                cur_sizes = self.get_element(self.wait, EC.presence_of_all_elements_located, By.CLASS_NAME, "sizesListItem--QcbQx", default=[])
                if i >= len(cur_sizes):
                    break            
                button = self.get_element(cur_sizes[i], EC.element_to_be_clickable, By.CLASS_NAME, "sizesListButton--WuH9K")                
                self.driver.execute_script("arguments[0].click();", button)
                button_buy = self.get_element(self.wait, EC.element_to_be_clickable, By.CLASS_NAME, "buyNowButton--akeKg")                
                self.driver.execute_script("arguments[0].click();", button_buy)
                
                good_variable_string = self.get_element(self.wait, EC.visibility_of_element_located, By.CLASS_NAME, "mo-typography_variable", timeout=3)                    
                if good_variable_string and good_variable_string.get_attribute("textContent"):
                    print(good_variable_string.text, good_amount)
                    digits = ''.join([e for e in good_variable_string.text if e.isdigit()])
                    if digits:
                        good_amount += int(digits)
                     
                button_back = self.get_element(self.wait, EC.element_to_be_clickable, By.CLASS_NAME, "btnBack--nQHnl")                
                self.driver.execute_script("arguments[0].click();", button_back)                
            except Exception as e:
                print(f"Ошибка при обработке размера с индексом {i}: {e}")                
                continue
        return good_amount
            
    def get_article_info(self) -> list[dict]:
        result = []
        for i, url in enumerate(self.articles_urls[:20]):
            try:
                print(f"{i + 1}) {url}")
                self.driver.get(url)
                article = [e for e in url.split("/") if e]
                title = self.get_element(self.wait, EC.presence_of_element_located, By.CLASS_NAME, "productTitle--lfc4o").text
                price = self.get_element(self.wait, EC.presence_of_element_located, By.CLASS_NAME, "priceBlockFinalPrice--iToZR").text
                features, description = self.get_features_and_description()
                images_urls = self.get_images_urls()          
                seller_name = self.get_element(self.wait, EC.presence_of_element_located, By.CLASS_NAME, "sellerInfoNameDefaultText--qLwgq").text
                seller_url = self.get_element(self.wait, EC.presence_of_element_located, By.CLASS_NAME, "sellerInfoButtonLink--RoLBz").get_attribute("href")
                sizes_elements = self.get_sizes()
                sizes = [s.text for s in sizes_elements if s]
                # self.driver.execute_script("window.scrollBy(0, 500);")
                rating_element = self.get_element(self.wait, EC.presence_of_element_located, By.CLASS_NAME, "productReviewRating--PD7fr").text
                rating, reviews = rating_element.split("·") if "·" in rating_element else ("0.0", "0")
                ramaining_goods = self.get_ramaining_goods()
                
                result.append({
                    "url": url,
                    "article": article[3] if len(article) > 3 else "unknown",
                    "title": title,
                    "price": int(''.join([e for e in price if e.isdigit()])),
                    "description": description,
                    "features": json.dumps(features, ensure_ascii=False),
                    "images_urls": ', '.join(images_urls),                
                    "seller_name": seller_name,
                    "seller_url": seller_url,
                    "sizes": ', '.join(sizes),
                    "ramaining_goods": ramaining_goods,
                    "rating": float(rating.strip().replace(",", ".")),
                    "reviews": ''.join([e for e in reviews.strip() if e.isdigit()])
                })
            except Exception as e:
                print(f"Ошибка при парсинге ссылки {url}: {e}")
                continue
        pprint.pprint(result)
        return result