from app import JumiaScraperApp

if __name__ == "__main__":
    base_url = "https://www.jumia.ma/mlp-electromenager"
    app = JumiaScraperApp(base_url, threads=5)
    app.run()
