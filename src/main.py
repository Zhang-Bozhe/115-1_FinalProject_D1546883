"""main.py：盆栽澆水提醒 電腦端主程式。

訂閱 ESP32 的 MQTT 資料 → 顯示 → 存 CSV → 收完後算統計並發布結果。
執行方式：在 src 資料夾執行 uv run main.py
"""

import json
import time

import paho.mqtt.client as mqtt

import analysis
import storage
import mqtt_config as config  # 帳密放這裡（已列入 .gitignore）

CSV_PATH = "plant_log.csv"
history = []        # 存放每一筆讀數（dict）
low_soil = 30       # 太乾門檻，啟動時由使用者輸入
login_failed = False  # broker 拒絕登入時設成 True，讓主迴圈停下來


def ask_int(prompt, low, high):
    """請使用者輸入 low～high 的整數，輸入錯誤就重問，最後回傳該整數。"""
    while True:
        try:
            number = int(input(f"{prompt}（{low}～{high}）："))
            if low <= number <= high:
                return number
            print("超出範圍，請重新輸入")
        except ValueError:
            print("請輸入整數")


def connect_with_retry(client, attempt=1, delay=1):
    """遞迴重試連線：失敗就等 delay 秒、等待時間加倍後再呼叫自己。

    終止條件：連線成功回傳 True；試滿 5 次回傳 False。
    """
    try:
        client.connect(config.BROKER_HOST, config.BROKER_PORT)
        return True                       # 終止條件 1：連線成功
    except OSError as e:
        print(f"第 {attempt} 次連線失敗：{e}")
        if attempt >= 5:
            return False                  # 終止條件 2：試滿 5 次
        print(f"{delay} 秒後重試")
        time.sleep(delay)
        return connect_with_retry(client, attempt + 1, delay * 2)


def on_connect(client, userdata, flags, reason_code, properties):
    """broker 回應登入結果：成功就訂閱，失敗就印出原因並停止。"""
    global login_failed
    if reason_code.is_failure:
        print(f"[登入失敗] broker 回應：{reason_code}")
        print("請檢查 mqtt_config.py 的帳號、密碼、CLIENT_ID")
        login_failed = True
        client.disconnect()  # 停止自動重連
        return
    print(f"已連線，訂閱 {config.DATA_TOPIC}")
    client.subscribe(config.DATA_TOPIC)


def on_message(client, userdata, msg):
    """收到資料：解析 → 判斷門檻 → 顯示 → 存 CSV → 加入 history。"""
    reading = analysis.parse_reading(msg.payload)
    if reading is None:
        return
    if reading["soil"] < low_soil:
        advice = "太乾了，該澆水！"
    else:
        advice = "水分充足"
    print(f"[{reading['time']}] 土壤 {reading['soil']:5.1f}%  "
          f"溫度 {reading['temp']}  濕度 {reading['hum']}  {advice}")
    storage.save_reading(CSV_PATH, reading)
    history.append(reading)


def main():
    """主程式：輸入設定 → 連線 → 收資料 → 印統計 → 發布統計。"""
    global low_soil
    count = ask_int("要接收幾筆資料", 1, 100)
    low_soil = ask_int("土壤濕度低於幾 % 算太乾", 0, 100)

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=config.CLIENT_ID)
    client.username_pw_set(config.USERNAME, config.PASSWORD)
    client.on_connect = on_connect
    client.on_message = on_message

    if not connect_with_retry(client):
        print("連不上 broker，程式結束")
        return

    client.loop_start()  # 背景接收訊息
    try:
        while len(history) < count and not login_failed:  # 收滿或登入失敗就離開
            time.sleep(0.5)
    except KeyboardInterrupt:
        print("提早結束")

    stats = analysis.calc_stats([r["soil"] for r in history])
    if stats:
        print(f"土壤濕度：平均 {stats['avg']:.1f}%，"
              f"最低 {stats['min']:.1f}%，最高 {stats['max']:.1f}%")
        client.publish(config.SUMMARY_TOPIC, json.dumps(stats)).wait_for_publish(5)
        print(f"已發布統計到 {config.SUMMARY_TOPIC}")
    client.loop_stop()
    client.disconnect()


if __name__ == "__main__":
    main()
