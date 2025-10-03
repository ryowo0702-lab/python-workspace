import requests
from bs4 import BeautifulSoup
import pdfplumber
import pandas as pd
import re
from datetime import datetime

# ✅ PDFリンク一覧をスクレイピングして辞書化
base_url = "https://jra.jp/keiba/baba/archive/2025pdf/"
page_url = "https://jra.jp/keiba/baba/archive/2025.html"
r = requests.get(page_url)
soup = BeautifulSoup(r.content, "html.parser")

pdf_dict = {}
for a in soup.find_all("a", href=True):
    href = a["href"]
    if href.endswith(".pdf") and "tokyo" in href:
        text = a.get_text()
        match = re.search(r"(\d{1,2})月(\d{1,2})日", text)
        if match:
            month, day = match.groups()
            date = datetime(year=2025, month=int(month), day=int(day)).strftime("%Y-%m-%d")
            pdf_name = href.split("/")[-1]
            pdf_dict[pdf_name] = date

# ✅ 開催順に並べる
sorted_pdfs = sorted(pdf_dict.items(), key=lambda x: x[1])

# ✅ 既存CSVから処理済みの開催地＋日付セットを取得
try:
    df_existing = pd.read_csv("baba_data.csv")
    processed_keys = set(zip(df_existing["venue"], df_existing["date"]))
except FileNotFoundError:
    df_existing = pd.DataFrame(columns=["venue", "date", "cushion", "turf_moisture", "dirt_moisture"])
    processed_keys = set()

# ✅ 未処理のPDFだけ抽出
unprocessed_pdfs = []
for pdf_name, date in sorted_pdfs:
    venue = pdf_name.split(".")[0].rstrip("0123456789")
    key = (venue, date)
    if key not in processed_keys:
        unprocessed_pdfs.append((pdf_name, venue, date))
    else:
        print(f"⏩ Skipped (already processed): {venue} {date}")

# ✅ PDFからデータ抽出
def extract_baba_info(pdf_path, venue):
    with pdfplumber.open(pdf_path) as pdf:
        text = "\n".join(p.extract_text() for p in pdf.pages if p.extract_text())
    pattern = r"(\d{1,2})月(\d{1,2})日.*?(\d{1,2}\.\d)\s+(\d{1,2}:\d{2})\s+([\d.]+)\s+([\d.]+)"
    results = []
    for match in re.findall(pattern, text):
        month, day, cushion, time, turf, dirt = match
        date = datetime(year=2025, month=int(month), day=int(day)).strftime("%Y-%m-%d")
        results.append({
            "venue": venue,
            "date": date,
            "cushion": cushion,
            "turf_moisture": turf,
            "dirt_moisture": dirt
        })
    return results

# ✅ 新規データ蓄積
new_rows = []
for pdf_name, venue, date in unprocessed_pdfs:
    r = requests.get(base_url + pdf_name)
    if r.ok:
        with open(pdf_name, "wb") as f:
            f.write(r.content)
        print(f"✅ Downloaded: {pdf_name}")
        new_rows.extend(extract_baba_info(pdf_name, venue))
    else:
        print(f"❌ Failed to download: {pdf_name}")

# ✅ CSVに統合・重複更新
df_new = pd.DataFrame(new_rows)
df_combined = pd.concat([df_existing, df_new])
df_combined.drop_duplicates(subset=["venue", "date"], keep="last", inplace=True)
df_combined.sort_values(by="date").to_csv("baba_data.csv", index=False)

print("✅ baba_data.csv に最新データを統合しました")