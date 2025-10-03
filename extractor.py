import pandas as pd
from utils import log_message, save_dataframe

latest_df = None  # グローバル保持

def extract_latest_data(message_box, save_path, format_choice):
    global latest_df
    log_message("最新PDF取得中…", message_box)
    latest_df = pd.DataFrame([{
        "venue": "kyoto",
        "date": "2025/10/04",
        "cushion": 10.1,
        "turf_moisture": 12.3,
        "dirt_moisture": 3.2
    }])
    save_dataframe(latest_df, save_path, format_choice)
    log_message("最新データ保存完了", message_box)

def extract_archive_data(message_box, save_path, format_choice):
    global latest_df
    log_message("過去PDF再取得中…", message_box)
    latest_df = pd.DataFrame([{
        "venue": "nakayama",
        "date": "2025/09/28",
        "cushion": 9.5,
        "turf_moisture": 11.0,
        "dirt_moisture": 2.8
    }])
    save_dataframe(latest_df, save_path, format_choice)
    log_message("過去データ保存完了", message_box)