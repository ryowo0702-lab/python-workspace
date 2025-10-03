import pdfplumber
import pandas as pd
import re

def extract_from_text_block(text):
    venue = "京都"
    year = 2025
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

# ステップ1：PDFからテキスト抽出
pdf_path = "temp/kyoto02.pdf"

with pdfplumber.open(pdf_path) as pdf:
    text = "\n".join(page.extract_text() or "" for page in pdf.pages)

# ステップ2：抽出処理
rows = extract_from_text_block(text)

# ステップ3：CSV保存
if rows:
    df = pd.DataFrame(rows)
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df.sort_values(by="date", inplace=True)
    df.to_csv("kyoto02_extracted.csv", index=False, encoding="utf-8-sig")
    print("🎉 kyoto02_extracted.csv を生成しました")
else:
    print("⚠️ 抽出できるデータが見つかりませんでした")