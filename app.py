import csv
import threading
from queue import Queue
from category_scraper import CategoryScraper
from product_scraper import ProductScraper

class JumiaScraperApp:
    def __init__(self, base_category_url, threads=5):
        self.base_category_url = base_category_url.rstrip('/')
        self.products_data = []
        self.all_keys = set()
        self.queue = Queue()
        self.threads = threads
        self.lock = threading.Lock()

    def worker(self):
        while True:
            product_url = self.queue.get()
            if product_url is None:
                self.queue.task_done()
                break
            scraper = ProductScraper(product_url)
            product_data = scraper.scrape()
            if product_data:
                with self.lock:
                    self.products_data.append(product_data)
                    self.all_keys.update(product_data.keys())
                    current_index = len(self.products_data)
                    name = product_data.get("Name", "N/A")
                    print(f"[Product {current_index}] Scraped: {name} — {product_url}")
            self.queue.task_done()

    def run(self):
        # Start workers
        threads = []
        for _ in range(self.threads):
            t = threading.Thread(target=self.worker, daemon=True)
            t.start()
            threads.append(t)

        max_pages = 50
        for page_num in range(1, max_pages + 1):
            page_url = f"{self.base_category_url}?page={page_num}#catalog-listing"
            print(f"\nChecking page {page_url}")

            if not CategoryScraper.is_page_valid(page_url):
                print("Stopping: page is invalid or empty.")
                break

            urls = CategoryScraper(page_url).fetch_product_urls()
            print(f"Found {len(urls)} products.")

            if not urls:
                break

            # Push product URLs into queue
            for url in urls:
                self.queue.put(url)

        # Block until all tasks are done
        self.queue.join()

        # Stop workers
        for _ in range(self.threads):
            self.queue.put(None)

        for t in threads:
            t.join()

        print("\nWriting all data to CSV...")
        self.write_to_csv("scraped_data.csv")
        print("✅ Scraping completed.")

    def write_to_csv(self, filename):
        ordered_keys = ["Name", "Price", "URL"] + sorted(k for k in self.all_keys if k not in ("Name", "Price", "URL"))
        with open(filename, mode='w', newline='', encoding='utf-8-sig') as file:
            writer = csv.DictWriter(file, fieldnames=ordered_keys)
            writer.writeheader()
            for data in self.products_data:
                row = {key: data.get(key, "") for key in ordered_keys}
                writer.writerow(row)
