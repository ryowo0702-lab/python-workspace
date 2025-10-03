import csv
from datetime import datetime

def normalize_date(date_str):
    # スラッシュ形式なら変換、ハイフン形式ならそのまま
    if "/" in date_str:
        try:
            return datetime.strptime(date_str, "%Y/%m/%d").strftime("%Y-%m-%d")
        except ValueError:
            return date_str  # 変換できない場合はそのまま
    return date_str

rows = []
with open("baba_data_fixed.csv", newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for row in reader:
        row["date"] = normalize_date(row["date"])
        rows.append(row)

# ✅ 上書き保存（整形済み）
with open("baba_data_fixed.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=["venue", "date", "cushion", "turf_moisture", "dirt_moisture"])
    writer.writeheader()
    writer.writerows(rows)

print("✅ baba_data_fixed.csv の日付を YYYY-MM-DD に整形しました")