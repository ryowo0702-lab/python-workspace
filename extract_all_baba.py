import os
import re
import requests
import pdfplumber
import pandas as pd
from bs4 import BeautifulSoup
from tqdm import tqdm

# PDFリンク取得
def get_pdf_links():
    url = "https://www.jra.go.jp/keiba/baba/archive/"
    res = requests.get(url)
    soup = BeautifulSoup(res.content, "html.parser")
    links = [a["href"] for a in soup.find_all("a", href=re.compile(r"archive/.+\.pdf$"))]
    print(f"🔗 PDFリンク取得数: {len(links)}")
    return links

# PDFダウンロード
def download_pdfs(links):
    os.makedirs("temp", exist_ok=True)
    for link in links:
        filename = os.path.basename(link)
        pdf_path = os.path.join("temp", filename)
        if not os.path.exists(pdf_path):
            pdf_url = f"https://www.jra.go.jp{link}"
            r = requests.get(pdf_url)
            with open(pdf_path, "wb") as f:
                f.write(r.content)

# テキストからデータ抽出
def extract_from_text_block(text, venue="不明", year=2025):
    rows = []
    pattern = re.compile(
        r"(\d{1,2})月\s*(\d{1,2})日.*?(\d{1,2}\.\d).*?"
        r"(\d{1,2}\.\d)\s+(\d{1,2}\.\d)\s+"
        r"(\d{1,2}\.\d)\s+(\d{1,2}\.\d)"
    )

    for match in pattern.finditer(text):
        month, day = int(match.group(1)), int(match.group(2))
        date = f"{year}/{month:02}/{day:02}"
        cushion = float(match.group(3))
        turf_moisture = (float(match.group(4)) + float(match.group(5))) / 2
        dirt_moisture = (float(match.group(6)) + float(match.group(7))) / 2

        rows.append({
            "venue": venue,
            "date": date,
            "cushion": cushion,
            "turf_moisture": turf_moisture,
            "dirt_moisture": dirt_moisture
        })

    return rows

# メイン処理
def process_all_pdfs():
    links = get_pdf_links()
    download_pdfs(links)

    all_rows = []
    for link in tqdm(links, desc="📦 PDF抽出中"):
        filename = os.path.basename(link)
        pdf_path = os.path.join("temp", filename)

        # venue推定（ファイル名から）
        venue_match = re.search(r"(sapporo|hakodate|fukushima|niigata|tokyo|nakayama|chukyo|kyoto|hanshin|kokura)", filename.lower())
        venue = venue_match.group(1) if venue_match else "不明"

        try:
            with pdfplumber.open(pdf_path) as pdf:
                text = "\n".join(page.extract_text() or "" for page in pdf.pages)
        except Exception as e:
            print(f"❌ PDF読み込み失敗: {filename} | {e}")
            continue

        rows = extract_from_text_block(text, venue=venue)
        all_rows.extend(rows)

    if all_rows:
        df = pd.DataFrame(all_rows)
        df["date"] = pd.to_datetime(df["date"], errors="coerce")
        df.sort_values(by=["venue", "date"], inplace=True)

        # 小数点整形（美しさのため）
        df["cushion"] = df["cushion"].round(2)
        df["turf_moisture"] = df["turf_moisture"].round(2)
        df["dirt_moisture"] = df["dirt_moisture"].round(2)

        df.to_csv("baba_data.csv", index=False, encoding="utf-8-sig")
        print("🎉 baba_data.csv を生成しました")
    else:
        print("⚠️ 有効なデータが抽出されませんでした")

if __name__ == "__main__":
    process_all_pdfs()