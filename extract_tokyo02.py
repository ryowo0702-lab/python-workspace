import requests
import pdfplumber
import re
import csv
from datetime import datetime

# ✅ PDFダウンロード
url = "https://jra.jp/keiba/baba/archive/2025pdf/tokyo02.pdf"
pdf_filename = "tokyo02.pdf"
r = requests.get(url)
if r.ok:
    with open(pdf_filename, "wb") as f:
        f.write(r.content)
    print(f"✅ PDF saved: {pdf_filename}")
else:
    print(f"❌ Failed to download PDF")

# ✅ 開催地抽出（ファイル名から）
def get_venue_from_filename(filename):
    return filename.split(".")[0].rstrip("0123456789")

# ✅ クッション値・含水率抽出（YYYY-MM-DD形式）
def extract_baba_info(pdf_path):
    with pdfplumber.open(pdf_path) as pdf:
        text = "\n".join(p.extract_text() for p in pdf.pages if p.extract_text())
    pattern = r"(\d{1,2})月(\d{1,2})日.*?(\d{1,2}\.\d)\s+(\d{1,2}:\d{2})\s+([\d.]+)\s+([\d.]+)"
    results = []
    for match in re.findall(pattern, text):
        month, day, cushion, time, turf, dirt = match
        date = datetime(year=2025, month=int(month), day=int(day)).strftime("%Y-%m-%d")
        results.append({
            "venue": get_venue_from_filename(pdf_path),
            "date": date,
            "cushion": cushion,
            "turf_moisture": turf,
            "dirt_moisture": dirt
        })
    return results

# ✅ CSV保存（蓄積型）
csv_filename = "baba_data.csv"
data = extract_baba_info(pdf_filename)
with open(csv_filename, "a", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=["venue", "date", "cushion", "turf_moisture", "dirt_moisture"])
    if f.tell() == 0:
        writer.writeheader()
    for row in data:
        writer.writerow(row)

print(f"✅ Data appended to CSV: {csv_filename}")