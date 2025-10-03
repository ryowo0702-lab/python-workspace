print("こんにちは、亮さん！Pythonが動いています！")
import PySimpleGUI as sg

layout = [
    [sg.Text("JRA 馬場情報 PDF 管理ツール")],
    [sg.Button("未取得PDFをチェック"), sg.Button("手動で取得")],
    [sg.Output(size=(80, 20))],
    [sg.Button("終了")]
]

window = sg.Window("JRA PDF Manager", layout)

while True:
    event, values = window.read()
    if event == "終了" or event == sg.WIN_CLOSED:
        break
    elif event == "未取得PDFをチェック":
        print("🔍 未取得PDFを確認中...")
        # ここにチェック＆取得処理を呼び出す
    elif event == "手動で取得":
        print("📥 手動取得モード起動")
        # ここにPDF URL入力 → 取得処理を呼び出す
        
        

window.close()