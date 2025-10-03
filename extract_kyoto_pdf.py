import os
import re
import requests
import pdfplumber
import pandas as pd
from tqdm import tqdm
from bs4 import BeautifulSoup
from datetime import datetime

def extract_baba_info(pdf_path):
    try:
        with pdfplumber.open(pdf_path) as pdf:
            # PDF中身確認（デバッグ時に有効化）
            # for i, page in enumerate(pdf.pages):
            #     print(f"\n--- Page {i+1} ---")
            #     print(page.extract_text())

            text = "\n".join(page.extract_text() or "" for page in pdf.pages)

        # venue抽出
        venue_match = re.search(r"(札幌|函館|福島|新潟|東京|中山|中京|京都|阪神|小倉)", text)
        venue = venue_match.group(1).lower() if venue_match else "不明"

        # date抽出（西暦・令和両対応）
        date_match = re.search(r"(\d{4})年\s*(\d{1,2})月\s*(\d{1,2})日", text)
        if date_match:
            year, month, day = date_match.groups()
            date = f"{year}/{int(month):02}/{int(day):02}"
        else:
            reiwa_match = re.search(r"令和\s*([1-9])年\s*(\d{1,2})月\s*(\d{1,2})日", text)
            if reiwa_match:
                year = 2018 + int(reiwa_match.group(1))
                month = int(reiwa_match.group(2))
                day = int(reiwa_match.group(3))
                date = f"{year}/{month:02}/{day:02}"
            else:
                date = "不明"

        # 数値抽出（クッション値・芝・ダート）
        cushion_match = re.search(r"クッション値[：:\s]*([\d.]+)", text)
        turf_match = re.search(r"芝の馬場水分[：:\s]*([\d.]+)", text)
        dirt_match = re.search(r"ダートの馬場水分[：:\s]*([\d.]+)", text)

        cushion = float(cushion_match.group(1)) if cushion_match else None
        turf_moisture = float(turf_match.group(1)) if turf_match else None
        dirt_moisture = float(dirt_match.group(1)) if dirt_match else None

        # 異常値フィルタリング
        if cushion and not (7.5 <= cushion <= 10.5):
            cushion = None
        if turf_moisture and not (0 <= turf_moisture <= 30):
            turf_moisture = None
        if dirt_moisture and not (0 <= dirt_moisture <= 30):
            dirt_moisture = None

        if venue != "不明" and date != "不明":
            print(f"✅ venue: {venue}, date: {date}")
        else:
            print(f"⚠️ venue/date 不明: {pdf_path}")

        return {
            "venue": venue,
            "date": date,
            "cushion": cushion,
            "turf_moisture": turf_moisture,
            "dirt_moisture": dirt_moisture
        }

    except Exception as e:
        print(f"❌ PDF抽出失敗: {pdf_path} | {e}")
        return None

# PDFリンクの取得と柔軟化
def get_pdf_links():
    url = "https://www.jra.go.jp/keiba/baba/"
    res = requests.get(url)
    soup = BeautifulSoup(res.content, "html.parser")
    links = [a["href"] for a in soup.find_all("a", href=re.compile(r"archive/.+\.pdf$"))]
    print(f"🔗 PDFリンク取得数: {len(links)}")
    return links

# メイン処理
def main():
    pdf_links = get_pdf_links()

    use_local = False
    if not pdf_links:
        print("⚠️ PDFリンク取得失敗。ローカルPDFを再処理します")
        if not os.path.exists("temp"):
            print("⚠️ ローカルPDFフォルダ 'temp' が存在しません")
            return
        pdf_links = [os.path.join("temp", f) for f in os.listdir("temp") if f.endswith(".pdf")]
        use_local = True

    os.makedirs("temp", exist_ok=True)

    new_rows = []
    for link in tqdm(pdf_links, desc="📦 PDF処理中"):
        if use_local:
            pdf_path = link
        else:
            filename = os.path.basename(link)
            pdf_path = os.path.join("temp", filename)
            if not os.path.exists(pdf_path):
                pdf_url = f"https://www.jra.go.jp{link}"
                r = requests.get(pdf_url)
                with open(pdf_path, "wb") as f:
                    f.write(r.content)

        info = extract_baba_info(pdf_path)
        if info and info["venue"] != "不明" and info["date"] != "不明":
            new_rows.append(info)

    csv_path = "baba_data.csv"
    if new_rows:
        df_new = pd.DataFrame(new_rows)
        df_new["date"] = pd.to_datetime(df_new["date"], errors="coerce")
        df_new.sort_values(by=["venue", "date"], inplace=True)

        if os.path.exists(csv_path):
            df_old = pd.read_csv(csv_path)
            df_combined = pd.concat([df_old, df_new], ignore_index=True).drop_duplicates()
        else:
            df_combined = df_new

        try:
            df_combined.to_csv(csv_path, index=False, encoding="utf-8-sig")
            print("🎉 baba_data.csv に最新データを統合しました")
        except PermissionError:
            print("⚠️ CSV保存に失敗しました。ファイルが開いていないか確認してください")
    else:
        print("⚠️ 有効な開催データが抽出されなかったため、CSVは生成されませんでした")

if __name__ == "__main__":
    main()