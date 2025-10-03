from datetime import datetime, timedelta
import time, json, os
import pandas as pd

def get_race_days():
    return ["2025-10-01"]  # ← 今日の日付を仮設定

def get_cancelled_days():
    # テスト用に中止日なし
    return []  # ← 空リストならすべて開催とみなす

def load_config():
    with open("config.json", "r") as f:
        config = json.load(f)
    # 保存フォルダが存在しない場合は現在のフォルダに変更
    if not os.path.exists(config["save_folder"]):
        config["save_folder"] = os.getcwd()
        print("保存フォルダが見つかりません → 現在のフォルダに変更しました")
    return config

def is_race_day(today):
    # TODO: 開催日リストと照合
    return today.strftime("%Y-%m-%d") in get_race_days()

def is_cancelled(today):
    # TODO: 中止日リストと照合
    return today.strftime("%Y-%m-%d") in get_cancelled_days()

def extract_and_save(save_path):
    df = pd.DataFrame([{
        "venue": "kyoto",
        "date": datetime.today().strftime("%Y-%m-%d"),
        "cushion": 10.1,
        "turf_moisture": 12.3,
        "dirt_moisture": 3.2
    }])
    df["date"] = pd.to_datetime(df["date"]).dt.strftime("%Y-%m-%d")
    df.to_csv(save_path, index=False)
    print(f"[{datetime.now()}] 抽出成功 → {save_path}")

def main():
    config = load_config()
    now = datetime.now()
    today = now.date()

    if not is_race_day(now):
        print("本日はJRA開催日ではありません → 抽出スキップ")
        return
    if is_cancelled(now):
        print("本日の開催は中止されています → 抽出スキップ")
        return

    scheduled = datetime.combine(today, datetime.strptime(config["scheduled_time"], "%H:%M").time())
    deadline = scheduled + timedelta(minutes=config["delay_limit_minutes"])
    save_path = os.path.join(config["save_folder"], config["filename"])

    while datetime.now() <= deadline:
        try:
            extract_and_save(save_path)
            return
        except Exception as e:
            print(f"抽出失敗 → {e}")
            time.sleep(config["retry_interval_minutes"] * 60)
            print("更新が遅れています。上限時間を超えました")

if __name__ == "__main__":
    main()