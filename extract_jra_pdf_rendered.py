from requests_html import HTMLSession
from bs4 import BeautifulSoup
import re
from urllib.parse import urljoin

def extract_keibajo(text):
    for name in [
        "中山", "阪神", "札幌", "函館", "福島",
        "新潟", "東京", "中京", "京都", "小倉"
    ]:
        if name in text:
            return name
    return "不明"

def extract_jra_pdf_dates():
    url = "https://www.jra.go.jp/keiba/rpdf/index.html"
    session = HTMLSession()
    res = session.get(url)
    res.html.render(timeout=20, sleep=2)  # JavaScriptを実行

    # HTML保存（任意）
    with open("jra_rpdf_rendered.html", "w", encoding="utf-8") as f:
        f.write(res.html.html)

    soup = BeautifulSoup(res.html.html, "html.parser")
    all_links = soup.find_all("a", href=True)

    print("✅ ページ取得完了（JavaScript実行後）")
    print(f"✅ <a> タグの数: {len(all_links)}")

    print("🔍 全リンク一覧（先頭50件）:")
    for i, a in enumerate(all_links[:50]):
        print(f"{i+1:03}: {a.get_text(strip=True)} → {a['href']}")

    pdf_info = []
    for a in all_links:
        href = a["href"]
        if ".pdf" in href:
            full_url = urljoin(url, href)
            text = a.get_text(strip=True)
            match = re.search(r"(\d{1,2})月(\d{1,2})日", text)
            if match:
                month, day = match.groups()
                keibajo = extract_keibajo(text)
                pdf_info.append({
                    "text": text,
                    "keibajo": keibajo,
                    "month": month.zfill(2),
                    "day": day.zfill(2),
                    "url": full_url
                })

    return pdf_info

if __name__ == "__main__":
    results = extract_jra_pdf_dates()
    print("\n📋 抽出結果一覧:")
    for item in results:
        print(f"{item['month']}月{item['day']}日 {item['keibajo']} → {item['url']}")