# MQTT Topic 規劃表

Broker：mqtt.clearsky.idv.tw，Port 1883（TCP，無TLS）

| Topic | 方向 | Payload 範例 | QoS | Retain | 說明 |
|---|---|---|---|---|---|
| D1546883/aita/esp32/plant | ESP32 → Broker → Node-RED、電腦端 | {"soil": 45, "temp": 25, "hum": 60, "state": "OK", "pump": 0} | 0 | 否 | 每 10 秒上報土壤濕度、溫濕度、狀態、馬達 |
| D1546883/aita/pc/summary | 電腦端 → Broker | {"avg": 42.7, "min": 20.0, "max": 70.0} | 0 | 否 | 電腦端收完資料後發布土壤濕度統計 |

## 選擇理由
- QoS 0：ESP32每10秒就有新資料，就算掉了一筆資料影響也不大，因為下一筆很快就會上傳，所以不需要重送。
- Retain 否：舊資料沒有參考價值，Dashboard等下一筆即可。
- 斷線時：ESP32會自動重新連Wi-Fi和MQTT，電腦端用遞迴重試（1→2→4→8 秒，最多5 次），DHT11讀不到時送null，電腦端顯示None，程式不會當掉。