# mqtt_config.example.py
# 使用方式：複製這個檔案，改名成 mqtt_config.py（放在同一個 src 資料夾），填入真正的帳密。
# mqtt_config.py 已列在 .gitignore，不會被上傳到 GitHub。

BROKER_HOST = "mqtt.clearsky.idv.tw"
BROKER_PORT = 1883
USERNAME = "你的MQTT帳號"
PASSWORD = "你的MQTT密碼"

# 注意：不能跟 ESP32 一樣用 "D1546883"，否則 broker 會把 ESP32 踢下線
CLIENT_ID = "D1546883-pc"

# 訂閱：ESP32 上傳感測資料的 topic
DATA_TOPIC = "D1546883/aita/esp32/plant"
# 發布：電腦端把統計結果送出去的 topic
SUMMARY_TOPIC = "D1546883/aita/pc/summary"
