# 盆栽澆水提醒（Plant Watering Reminder）

> 一句話說明：ESP32 量測土壤濕度與溫濕度，透過 MQTT 傳到 Node-RED 與電腦端程式，太乾時亮燈、響鈴並自動開馬達澆水。

## 1. 解決的情境（使用者故事）
（待補）

## 2. 硬體清單與接線表
（待補）

## 3. 系統架構圖、裝置爆炸圖
![系統架構圖](docs/architecture.png)
![裝置爆炸圖](docs/exploded_view.png)

## 4. MQTT Topic 規劃表
見 [docs/topics.md](docs/topics.md)

## 5. 安裝與執行步驟
1. 安裝 [uv](https://docs.astral.sh/uv/)
2. 電腦端程式：
   ```
   cd src
   uv sync
   copy mqtt_config.example.py mqtt_config.py   （再填入 broker 帳密）
   uv run main.py
   ```
3. Node-RED：匯入 `node-red/flow.json`，打開 http://127.0.0.1:1880/ui
4. ESP32：把 `esp32/wifi_config.example.py` 複製成 `wifi_config.py` 填好，和 `esp32/main.py` 一起上傳到板子

測試模組：在 src 資料夾執行 `uv run analysis.py`、`uv run storage.py`

## 6. 程式架構
| 檔案 | 功能 |
|---|---|
| src/main.py | 主程式：input() 驗證、`connect_with_retry()` 遞迴重連、MQTT 訂閱/發布、印統計 |
| src/storage.py | CSV 寫入（with open + try/except） |
| src/analysis.py | JSON 解析、統計（平均/最小/最大），含 assert 測試 |
| esp32/main.py | 讀土壤/DHT11、控制 RGB LED、蜂鳴器、繼電器馬達，每 10 秒 publish |

## 7. 已知問題與未來工作
（待補）

## 8. 參考資料與 AI 使用聲明
（待補）
