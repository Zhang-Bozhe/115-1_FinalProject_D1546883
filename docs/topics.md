# MQTT Topic 規劃表

Broker：mqtt.clearsky.idv.tw，Port 1883（TCP，無 TLS）

| Topic | 方向 | Payload 範例 | QoS | Retain | 說明 |
|---|---|---|---|---|---|
| D1546883/aita/esp32/plant | ESP32 → Broker → Node-RED、電腦端 | {"soil": 45, "temp": 25, "hum": 60, "state": "OK", "pump": 0} | 0 | 否 | 每 10 秒上報土壤濕度、溫濕度、狀態、馬達 |
| D1546883/aita/pc/summary | 電腦端 → Broker | {"avg": 42.7, "min": 20.0, "max": 70.0} | 0 | 否 | 電腦端收完資料後發布土壤濕度統計 |

## 選擇理由（待補充成自己的話）
- QoS 0：每 10 秒就有新資料，掉一筆影響不大，不需要重送。
- Retain 否：舊資料沒有參考價值，Dashboard 等下一筆即可。
- 斷線時：ESP32 重新連 Wi-Fi / MQTT；電腦端用遞迴重試退避（1→2→4→8 秒，最多 5 次）；DHT11 讀到 None 時送 null，電腦端顯示 None 不當機。
