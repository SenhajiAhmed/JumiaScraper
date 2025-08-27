from bs4 import BeautifulSoup
import re
from utils import safe_get

class ProductScraper:
    def __init__(self, product_url):
        self.product_url = product_url
        self.data = {}

    def scrape(self):
        response = safe_get(self.product_url)
        if not response:
            return None

        self.data["URL"] = self.product_url
        soup = BeautifulSoup(response.text, 'html.parser')
        jm_div = soup.find('div', id='jm')
        if not jm_div:
            print(f"Div with id 'jm' not found: {self.product_url}")
            return None

        # Name
        name_tag = jm_div.find('h1', class_='-fs20 -pts -pbxs')
        self.data["Name"] = name_tag.get_text(strip=True) if name_tag else "N/A"

        # Price
        price_tag = jm_div.find('span', class_='-b -ubpt -tal -fs24 -prxs')
        self.data["Price"] = price_tag.get_text(strip=True) if price_tag else "N/A"

        # Descriptions
        articles = jm_div.find_all('article', class_='col8 -pvs')
        for idx, article in enumerate(articles[:-1]):
            title_div = article.find('div', class_='card-b -fh')
            base_title = title_div.find('h2').get_text(strip=True) if title_div and title_div.find('h2') else f"Section {idx+1}"
            lis = article.find_all('li')
            if lis:
                li_combined = " / ".join(li.get_text(strip=True) for li in lis)
                self.data[f"{base_title} (li)"] = li_combined
            ps = article.find_all('p')
            if ps:
                p_combined = " / ".join(p.get_text(strip=True) for p in ps)
                self.data[f"{base_title} (p)"] = p_combined

        # Specs table
        if articles:
            last_article = articles[-1]
            for li in last_article.find_all('li'):
                text = li.get_text(strip=True)
                match = re.match(r'^(.+?):\s*(.+)$', text)
                if match:
                    key, value = match.group(1).strip(), match.group(2).strip()
                    self.data[key] = value

        return self.data
