# keiba_scraper.py

# ① ライブラリのインポート
import pandas as pd
import requests
from bs4 import BeautifulSoup
import time
from datetime import datetime, timedelta
from tqdm import tqdm

# ② レースID生成関数（過去3か月分）
def generate_race_ids(months=3):
    today = datetime.today()
    start_date = today - timedelta(days=30 * months)
    race_ids = []
    venues = ['01', '02', '03', '04', '05', '06', '07', '08', '09', '10']  # 場コード（仮）
    for single_date in pd.date_range(start=start_date, end=today):
        ymd = single_date.strftime('%Y%m%d')
        for venue in venues:
            for race_num in range(1, 13):
                race_id = f"{ymd}{venue}{race_num:02d}"
                race_ids.append(race_id)
    return race_ids

# ③ レースデータ取得関数（HTML解析＋DataFrame化）
def get_race_data(race_id):
    try:
        url = f"https://db.netkeiba.com/race/{race_id}/"
        response = requests.get(url)
        soup = BeautifulSoup(response.content, "lxml")

        table = soup.select_one("table.race_table_01")
        if table is None:
            return None

        rows = table.select("tr")[1:]  # ヘッダー除く
        data = []
        for row in rows:
            cols = row.select("td")
            if len(cols) < 13:
                continue
            data.append({
                "着順": cols[0].text.strip(),
                "馬名": cols[3].text.strip(),
                "騎手": cols[6].text.strip(),
                "タイム": cols[7].text.strip(),
                "通過": cols[12].text.strip()
            })

        race_df = pd.DataFrame(data)
        race_df["race_id"] = race_id
        return race_df

    except Exception as e:
        print(f"Error on {race_id}: {e}")
        return None

# ④ メイン処理（プログレスバー付き）
if __name__ == "__main__":
    race_ids = generate_race_ids(months=1)
    all_races = []

    for rid in tqdm(race_ids, desc="スクレイピング中", unit="レース"):
        df = get_race_data(rid)
        if df is not None:
            all_races.append(df)
        time.sleep(0.5)  # アクセス間隔

    if all_races:
        result_df = pd.concat(all_races, ignore_index=True)
        result_df.to_csv("jra_recent_3months.csv", index=False, encoding="utf-8-sig")
        print("✅ 保存完了：jra_recent_3months.csv")
    else:
        print("⚠ データが取得できませんでした")