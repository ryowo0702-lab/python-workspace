import tkinter as tk

def close_window():
    root.destroy()

def download_pdf():
    print("📥 PDF取得処理を実行")

def save_csv():
    print("💾 CSV保存処理を実行")

root = tk.Tk()
root.title("馬場情報職人ツール")

label = tk.Label(root, text="JRA 馬場情報ツール")
label.pack(pady=10)

pdf_button = tk.Button(root, text="PDF取得", command=download_pdf)
pdf_button.pack(pady=5)

csv_button = tk.Button(root, text="CSV保存", command=save_csv)
csv_button.pack(pady=5)

close_button = tk.Button(root, text="閉じる", command=close_window)
close_button.pack(pady=10)

root.mainloop()