import tkinter as tk
from tkinter import ttk, filedialog
import os
from extractor import extract_latest_data, extract_archive_data, latest_df
from utils import log_message, save_dataframe, get_next_update_time_custom

def launch_gui():
    global output_folder_entry, output_filename_entry, output_format_var, message_box
    global hour_spin, minute_spin, csv_folder_entry

    root = tk.Tk()
    root.title("抽出器")
    root.geometry("780x600")

    notebook = ttk.Notebook(root)
    notebook.pack(fill="both", expand=True)

    tab_extract = tk.Frame(notebook)
    tab_settings = tk.Frame(notebook)
    notebook.add(tab_extract, text="抽出")
    notebook.add(tab_settings, text="設定")

    # 取得時間指定（9:30）
    tk.Label(tab_settings, text="取得時間指定（時）").pack(pady=(20, 0))
    hour_var = tk.StringVar(value="9")
    hour_spin = tk.Spinbox(tab_settings, from_=0, to=23, width=5, textvariable=hour_var)
    hour_spin.pack()

    tk.Label(tab_settings, text="取得時間指定（分）").pack(pady=(10, 0))
    minute_var = tk.StringVar(value="30")
    minute_spin = tk.Spinbox(tab_settings, from_=0, to=59, width=5, textvariable=minute_var)
    minute_spin.pack()

    # 加工済みCSVの保存先
    tk.Label(tab_settings, text="加工CSVの保存先").pack(pady=(10, 0))
    csv_folder_entry = tk.Entry(tab_settings, width=60)
    csv_folder_entry.insert(0, os.path.join(os.path.expanduser("~"), "Desktop", "加工CSV"))
    csv_folder_entry.pack()
    tk.Button(tab_settings, text="フォルダ選択", command=lambda: csv_folder_entry.delete(0, tk.END) or csv_folder_entry.insert(0, filedialog.askdirectory())).pack()

    # クッション値保存機能の導入ラベル
    tk.Label(tab_settings, text="🏇 クッション値をファイルで出力", font=("Arial", 11, "bold")).pack(pady=(20, 5))

    # 抽出結果の出力形式
    tk.Label(tab_settings, text="抽出結果の出力形式").pack(pady=(10, 0))
    output_format_var = tk.StringVar(value="CSV")
    ttk.Combobox(tab_settings, textvariable=output_format_var, values=["CSV", "Excel"], state="readonly", width=10).pack()

    # 抽出結果の保存先フォルダ
    tk.Label(tab_settings, text="抽出結果の保存先フォルダ").pack(pady=(10, 0))
    output_folder_entry = tk.Entry(tab_settings, width=60)
    output_folder_entry.insert(0, os.path.join(os.path.expanduser("~"), "Desktop", "抽出結果"))
    output_folder_entry.pack()
    tk.Button(tab_settings, text="フォルダ選択", command=lambda: output_folder_entry.delete(0, tk.END) or output_folder_entry.insert(0, filedialog.askdirectory())).pack()

    # 抽出結果のファイル名
    tk.Label(tab_settings, text="抽出結果のファイル名（拡張子不要）").pack(pady=(10, 0))
    output_filename_entry = tk.Entry(tab_settings, width=40)
    output_filename_entry.insert(0, "cushion_data")
    output_filename_entry.pack()

    # 抽出データを出力（ボタン）
    tk.Button(tab_settings, text="抽出データを出力", command=lambda: export_to_selected_path()).pack(pady=(10, 20))

    # 抽出タブ：メッセージ欄＋ボタン群
    frame_msg = tk.Frame(tab_extract)
    frame_msg.pack(padx=10, pady=10)
    message_box = tk.Text(frame_msg, height=12, width=92, bg="#f0f0f0")
    message_box.pack(side=tk.LEFT)
    scrollbar = tk.Scrollbar(frame_msg)
    scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    message_box.config(yscrollcommand=scrollbar.set)
    scrollbar.config(command=message_box.yview)

    # 起動時に次回更新予定を語る
    def show_next_update_time():
        next_time = get_next_update_time_custom(hour_spin, minute_spin)
        message_box.insert(tk.END, f"次回更新予定：{next_time}\n")
        message_box.tag_add("blue", "1.0", "1.end")
        message_box.tag_config("blue", foreground="blue")

    show_next_update_time()

    frame_btn = tk.Frame(tab_extract)
    frame_btn.pack(pady=10)

    def get_full_save_path():
        folder = output_folder_entry.get()
        filename = output_filename_entry.get()
        ext = ".xlsx" if output_format_var.get() == "Excel" else ".csv"
        return os.path.join(folder, filename + ext)

    def export_to_selected_path():
        folder = output_folder_entry.get()
        name = output_filename_entry.get()
        format_choice = output_format_var.get()

        if not folder or not name:
            log_message("出力先フォルダとファイル名を指定してください。", message_box)
            return

        if latest_df is None or latest_df.empty:
            log_message("抽出結果がありません。先に抽出してください。", message_box)
            return

        ext = ".xlsx" if format_choice == "Excel" else ".csv"
        full_path = os.path.join(folder, name + ext)
        save_dataframe(latest_df, full_path, format_choice, message_box)

    def save_log():
        log_text = message_box.get("1.0", tk.END)
        save_path = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text files", "*.txt")])
        if save_path:
            with open(save_path, "w", encoding="utf-8") as f:
                f.write(log_text)
            log_message("ログを保存しました。", message_box)

    tk.Button(frame_btn, text="最新データ取得", command=lambda: extract_latest_data(message_box, get_full_save_path(), output_format_var.get())).pack(side=tk.LEFT, padx=5)
    tk.Button(frame_btn, text="過去データ再取得", command=lambda: extract_archive_data(message_box, get_full_save_path(), output_format_var.get())).pack(side=tk.LEFT, padx=5)
    tk.Button(frame_btn, text="ログ保存", command=save_log).pack(side=tk.LEFT, padx=5)
    tk.Button(frame_btn, text="終了", command=root.quit).pack(side=tk.LEFT, padx=5)

    root.mainloop()

if __name__ == "__main__":
    launch_gui()