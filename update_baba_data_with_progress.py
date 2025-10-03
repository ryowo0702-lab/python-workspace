import requests
from bs4 import BeautifulSoup
import pdfplumber
import pandas as pd
import re
from datetime import datetime
from tqdm import tqdm

# ✅ スクレイピング対象ページとPDFベースURL
page_url = "https://jra.jp/keiba/baba/archive/2025.html"
base_url = "https://jra.jp/keiba/baba/archive/2025pdf/"

# ✅ 開催地の候補一覧
venues = ["tokyo", "nakayama", "kyoto", "sapporo", "hakodate", "niigata", "fukushima", "chukyo", "hanshin", "kokura"]

# ✅ PDFリンク一覧をスクレイピングして辞書化 {(venue, date): pdf_name}
r = requests.get(page_url)
soup = BeautifulSoup(r.content, "html.parser")

pdf_dict = {}
for a in soup.find_all("a", href=True):
    href = a["href"]
    if href.endswith(".pdf"):
        venue_match = re.search(r"(" + "|".join(venues) + r")", href)
        date_match = re.search(r"(\d{1,2})月(\d{1,2})日", a.get_text())
        if venue_match and date_match:
            venue = venue_match.group(1)
            month, day = date_match.groups()
            date = datetime(year=2025, month=int(month), day=int(day)).strftime("%Y-%m-%d")
            pdf_name = href.split("/")[-1]
            pdf_dict[(venue, date)] = pdf_name

# ✅ 開催順に並べる
sorted_keys = sorted(pdf_dict.keys(), key=lambda x: x[1])

# ✅ 既存CSVから処理済みの開催地＋日付セットを取得
try:
    df_existing = pd.read_csv("baba_data.csv")
    processed_keys = set(zip(df_existing["venue"], df_existing["date"]))
except FileNotFoundError:
    df_existing = pd.DataFrame(columns=["venue", "date", "cushion", "turf_moisture", "dirt_moisture"])
    processed_keys = set()

# ✅ 未処理のPDFだけ抽出
unprocessed = [(venue, date, pdf_dict[(venue, date)]) for (venue, date) in sorted_keys if (venue, date) not in processed_keys]

# ✅ PDFダウンロード＋抽出関数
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

# ✅ PDFダウンロード＋データ抽出（📦 PDF処理中 → 📊 データ抽出中）
new_rows = []
for venue, date, pdf_name in tqdm(unprocessed, desc="📦 PDF処理中", unit="開催"):
    r = requests.get(base_url + pdf_name)
    if r.ok:
        with open(pdf_name, "wb") as f:
            f.write(r.content)
        for row in tqdm(extract_baba_info(pdf_name, venue), desc="📊 データ抽出中", unit="行", leave=False):
            new_rows.append(row)
    else:
        print(f"❌ Failed to download: {pdf_name}")

# ✅ CSV統合・重複更新（🧠 重複更新中）
df_new = pd.DataFrame(new_rows)
df_combined = pd.concat([df_existing, df_new])
df_combined.drop_duplicates(subset=["venue", "date"], keep="last", inplace=True)

for _ in tqdm(range(1), desc="🧠 重複更新中", unit="処理"):
    df_combined.sort_values(by="date").to_csv("baba_data.csv", index=False)

print("🎉 baba_data.csv に最新データを統合しました")