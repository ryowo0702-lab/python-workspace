from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import re
import json

def extract_keibajo(text):
    for name in [
        "中山", "阪神", "札幌", "函館", "福島",
        "新潟", "東京", "中京", "京都", "小倉"
    ]:
        if name in text:
            return name
    return "不明"

def extract_jra_pdf_links():
    base_url = "https://www.jra.go.jp/keiba/rpdf/index.html"
    results = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(base_url)
        page.wait_for_timeout(3000)

        # 開催日リンクを抽出
        links = [
            a.get_attribute("href")
            for a in page.query_selector_all("a")
            if a.get_attribute("href")
        ]
        target_links = [
            urljoin(base_url, l)
            for l in links
            if "/keiba/rpdf/" in l
        ]

        # 各リンク先ページでPDFを探す（iframe対応）
        for link in target_links:
            page.goto(link)
            page.wait_for_timeout(2000)

            for frame in page.frames:
                frame_html = frame.content()
                soup = BeautifulSoup(frame_html, "html.parser")
                for a in soup.find_all("a", href=True):
                    href = a["href"]
                    if ".pdf" in href:
                        full_url = urljoin(link, href)
                        text = a.get_text(strip=True)

                        # ✅ URLから日付抽出
                        match = re.search(r"/pdf/(\d{8})-", href)
                        if match:
                            yyyymmdd = match.group(1)
                            month = yyyymmdd[4:6]
                            day = yyyymmdd[6:8]
                        else:
                            month = "??"
                            day = "??"

                        keibajo = extract_keibajo(text + href)
                        match = re.search(r"/pdf/(\d{8})-", full_url)
                        if match:
                            yyyymmdd = match.group(1)
                            month = yyyymmdd[4:6]
                            day = yyyymmdd[6:8]
                        else:
                            month = "??"
                            day = "??"
                        if "mikata.pdf" not in full_url:
                            results.append({
                                "text": text,
                                "keibajo": keibajo,
                                "month": month,
                                "day": day,
                                "url": full_url
                            })

        browser.close()

        # 🔽 ここに追加！
        unique_results = []
        seen_urls = set()
        for item in results:
            if item["url"] not in seen_urls:
                unique_results.append(item)
                seen_urls.add(item["url"])
        results = unique_results

    return results

if __name__ == "__main__":
    results = extract_jra_pdf_links()
    print("\n📋 抽出結果一覧:")
    if not results:
        print("（PDFリンクが見つかりませんでした）")
    for item in results:
        print(f"{item['month']}月{item['day']}日 {item['keibajo']} → {item['url']}")

with open("jra_pdf_links.json", "w", encoding="utf-8-sig") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)
