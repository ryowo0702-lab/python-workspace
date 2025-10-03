import os
from datetime import datetime

def log_message(text, box=None):
    now = datetime.now().strftime("%y%m%d_%H:%M")
    if box is not None:
        box.insert("end", f"{now} {text}\n")
        box.see("end")
    else:
        print(f"{now} {text}")  # GUIがない場合はコンソールに出力

def save_dataframe(df, path, format_choice, box=None):
    try:
        if format_choice == "Excel":
            df.to_excel(path, index=False)
        else:
            df.to_csv(path, index=False)
        log_message(f"保存完了 → {path}", box)
    except Exception as e:
        log_message(f"保存失敗：{e}", box)

def get_next_update_time_custom(hour_spin, minute_spin):
    hour = hour_spin.get().zfill(2)
    minute = minute_spin.get().zfill(2)
    today = datetime.now().strftime("%m月%d日")
    return f"{today} {hour}:{minute}頃"
