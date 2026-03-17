import time
from src.parser import Parser
from src.product import WBProduct


if __name__ == "__main__":
    url = "https://www.wildberries.ru/catalog/0/search.aspx?search=%D0%BF%D0%B0%D0%BB%D1%8C%D1%82%D0%BE%20%D0%B8%D0%B7%20%D0%BD%D0%B0%D1%82%D1%83%D1%80%D0%B0%D0%BB%D1%8C%D0%BD%D0%BE%D0%B9%20%D1%88%D0%B5%D1%80%D1%81%D1%82%D0%B8"
    parser = Parser(url)
    start_time = time.time()
    data = parser.get_article_info()
    print(f"\n\nВремя парсинга: {time.time() - start_time:.2f} сек")
    parser.close()
    wb = WBProduct(data)
    wb.filter_items("products.xlsx", "products_filtered.xlsx")