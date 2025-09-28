import requests
from bs4 import BeautifulSoup

class DataFetcherAgent:
    SOURCE_URLS = {
        "Finance": "https://zakat.punjab.gov.pk/forms",
        "LDA": "https://lda.gop.pk/website/downloads.php",
        "Transport": "https://ptc.punjab.gov.pk/free_transport_card"
    }

    FALLBACK = {
        "Finance": "Zakat forms: https://zakat.punjab.gov.pk/forms",
        "LDA": "LDA downloads: https://lda.gop.pk/website/downloads.php",
        "Transport": "PTC free transport: https://ptc.punjab.gov.pk/free_transport_card"
    }

    def __init__(self):
        self.docs = {}

    def fetch_all(self):
        for key, url in self.SOURCE_URLS.items():
            self.docs[key] = self.safe_get_text(url) or self.FALLBACK[key]
        return self.docs

    def safe_get_text(self, url):
        try:
            r = requests.get(url, timeout=10, headers={"User-Agent": "Mozilla/5.0"})
            r.raise_for_status()
            soup = BeautifulSoup(r.text, "html.parser")
            el = soup.select_one("main, div#content, div.main-content, article")
            return el.get_text(separator="\n", strip=True) if el else soup.get_text(separator="\n", strip=True)
        except:
            return None
