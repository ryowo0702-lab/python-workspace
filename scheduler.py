import subprocess
import yaml

print("📦 スケジューラ登録スクリプトを開始します")

def register_task_from_config(config_path="config.yaml"):
    with open(config_path, 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)

    if not config.get("schedule", {}).get("enabled", False):
        print("🛑 スケジュールは無効です")
        return

    script_path = config["script_path"]
    task_name = config["schedule"].get("task_name", "AutoExtractTask")
    time = config["schedule"].get("time", "08:00")

    cmd = [
        "schtasks", "/create",
        "/tn", task_name,
        "/tr", f"python \"{script_path}\"",
        "/sc", "daily",
        "/st", time,
        "/f"
    ]

    try:
        subprocess.run(cmd, check=True)
        print(f"✅ タスク「{task_name}」を {time} に登録しました")
    except subprocess.CalledProcessError as e:
        print("⚠️ タスク登録に失敗しました:", e)
if __name__ == "__main__":
    register_task_from_config()