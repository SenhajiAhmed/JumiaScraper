from bs4 import BeautifulSoup
from utils import safe_get

class CategoryScraper:
    def __init__(self, category_url):
        self.category_url = category_url

    def fetch_product_urls(self):
        response = safe_get(self.category_url)
        if not response:
            return []

        soup = BeautifulSoup(response.content, "html.parser")
        container = soup.find("div", class_="-phs -pvxs row _no-g _4cl-3cm-shs", attrs={"data-catalog": "true"})
        if not container:
            print("No container found in category page.")
            return []

        articles = container.find_all("article", class_="prd _fb col c-prd")
        urls = []
        for article in articles:
            a_tags = article.find_all("a", href=True)
            if a_tags and len(a_tags) > 1:
                product_url = "https://www.jumia.ma" + a_tags[1]['href']
                urls.append(product_url)
        return urls

    @staticmethod
    def is_page_valid(url):
        response = safe_get(url)
        if not response:
            return False
        soup = BeautifulSoup(response.content, "html.parser")
        container = soup.find("div", class_="-phs -pvxs row _no-g _4cl-3cm-shs", attrs={"data-catalog": "true"})
        if container and container.find_all("article", class_="prd _fb col c-prd"):
            return True
        else:
            print(f"Page {url} contains no products.")
            return False
