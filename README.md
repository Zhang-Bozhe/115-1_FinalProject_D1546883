## 1. 專題名稱與一句話說明

> 專題名稱：
盆栽澆水提醒（Plant Watering Reminder）

> 一句話說明：
使用ESP32去量測土壤濕度與溫濕度，接著透過MQTT傳到Node-RED與電腦端程式，當土壤太乾時亮紅燈、並且蜂鳴器響一聲提醒，最後自動開馬達澆水。

- 課程：115-1 基礎程式設計（一）期末專題
- 學號_姓名：D1546883_張柏喆
- GitHub：https://github.com/Zhang-Bozhe/115-1_FinalProject_D1546883

## 2. 解決的情境（使用者故事）

**使用者故事：**
之前常聽家人因為忘記幫盆栽澆水導致植物枯萎，因此我希望藉由LED燈來表示盆栽的土壤溼度，在低於30%時亮起紅燈，而介於30%~50%時亮起黃燈，50%以上則是綠燈。

**現在怎麼處理？為什麼不夠好？**
- 現在只能用眼睛或手來判斷是否需要澆水，忙起來時可能好幾天都沒澆水，發現時葉子已經枯萎了。
- 用手摸只能知道土壤乾或濕，沒有準確的數字，也沒有紀錄的資料，不知道多久會乾一次。
- 遇到不在家好幾天的狀況，且沒有其他人可以幫忙澆水。

**這個系統怎麼解決：**
1. 每 10 秒量一次土壤濕度與溫濕度，換算成 0～100%。
2. 依濕度分三級：DRY（<30%）紅燈、WARN（30～50%）黃燈、OK（≥50%）綠燈。
3. 剛變成DRY時蜂鳴器響一聲提醒，DRY期間繼電器打開抽水馬達自動澆水。
4. 資料透過 MQTT 送到 Node-RED Dashboard（手機／電腦都能看），電腦端程式另外存成 CSV 並算統計。

## 3. 硬體清單與接線表

### 硬體清單（Bill of Materials）

| # | 元件 | 型號／規格 | 數量 | 用途 |
|---|---|---|---|---|
| 1 | ESP32 開發板 | ESP32 WROOM-32E（USB-C） | 1 | 主控板，跑 MicroPython |
| 2 | 麵包板 | 全尺寸麵包板 | 1 | 紅軌 3V3、藍軌 GND（共地） |
| 3 | 溫濕度感測器 | DHT11 模組 | 1 | 量測環境溫度、濕度 |
| 4 | 土壤濕度感測器 | 電阻式土壤濕度感測器（紅色 3-pin 板） | 1 | 量測土壤濕度（ADC） |
| 5 | RGB LED | 共陰極 RGB LED | 1 | 紅／黃／綠 三色燈號 |
| 6 | 電阻 | 1/4W 220Ω | 3 | LED 三色腳限流 |
| 7 | 蜂鳴器 | MH-FMD 無源蜂鳴器模組 | 1 | 變乾時提示音（PWM） |
| 8 | 繼電器 | JQC-3FF-S-Z 5V 繼電器模組 | 1 | 控制馬達電源 |
| 9 | 抽水馬達 | 5V DC 抽水馬達 | 1 | 自動澆水 |
| 10 | 水管 | 透明矽膠水管 | 1 | 接在馬達出水口 |
| 11 | 供電 | USB 線 + 筆電 | 1 | 筆電 USB 5V 供電給 ESP32 |
| 12 | 杜邦線 | 母對公、公對公 | 數條 | 連接元件與麵包板 |

### 接線表（表 3-1）

| 元件 | 元件腳位 | ESP32 腳位 | 電壓 | 備註 |
|---|---|---|---|---|
| 土壤濕度感測器 | VCC / GND / SIG | 3V3 / GND / **GPIO34** | 3.3V | ADC 類比輸入；越濕數值越大（空氣≈0、水≈3350） |
| DHT11 | VCC / GND / DATA | 3V3 / GND / **GPIO4** | 3.3V | 模組已內建上拉電阻 |
| RGB LED（共陰極） | R / G / B | **GPIO23 / GPIO22 / GPIO21** | 3.3V | 各串 220Ω；共陰極接 GND |
| 蜂鳴器 MH-FMD | VCC / GND / I/O | 3V3 / GND / **GPIO25** | 3.3V | 低電位觸發（0 響、1 靜音），PWM 發聲 |
| 繼電器模組 | VCC / GND / IN | VIN / GND / **GPIO18** | 5V | 高電位觸發（1 = 吸合） |
| 繼電器模組 | COM / NO | VIN / 馬達紅線 | 5V | 常開，吸合時馬達通電 |
| 抽水馬達 | 紅線 / 黑線 | 繼電器 NO / GND | 5V | 土壤 DRY 時抽水 |

完整逐腳位版本見 [docs/wiring_table.md](docs/wiring_table.md)。

## 4. 系統架構圖、裝置爆炸圖

![圖 3-1 裝置爆炸圖](docs/exploded_view.png)

圖 3-1：盆栽澆水提醒裝置爆炸圖（依實際作品配置）

![圖 3-2 系統與網路架構圖](docs/architecture.png)

圖 3-2：系統與網路架構圖（ESP32 → Wi-Fi → MQTT Broker → Node-RED／電腦端）

資料流：**ESP32 量測** → **Wi-Fi + MQTT 發布** → **Broker 轉送** → **Node-RED 顯示**、**電腦端判斷門檻、存CSV、算統計** → 電腦端再把統計結果發布回 Broker。

## 5. MQTT Topic 規劃表
見 [docs/topics.md](docs/topics.md)

| Topic | 方向 | QoS | Retain | 說明 |
|---|---|---|---|---|
| D1546883/aita/esp32/plant | ESP32 → Node-RED、電腦端 | 0 | 否 | 每 10 秒上報 soil、temp、hum、state、pump |
| D1546883/aita/pc/summary | 電腦端 → Broker | 0 | 否 | 收完資料後發布土壤濕度平均／最小／最大 |

## 6. 安裝與執行步驟
1. 安裝 [uv](https://docs.astral.sh/uv/)
2. 電腦端程式：
   ```
   cd src
   uv sync
   copy mqtt_config.example.py mqtt_config.py   （再填入 broker 帳密）
   uv run main.py
   ```
   執行後依提示輸入「要接收幾筆資料」與「低於幾%算太乾」，收滿後會印出統計並寫入`plant_log.csv`。
3. Node-RED：匯入 `node-red/flow.json`，在 mqtt-broker 節點填入自己的帳密後部署，打開http://127.0.0.1:1880/ui
4. ESP32：把`esp32/wifi_config.example.py`複製成`wifi_config.py`填好，和`esp32/main.py`一起上傳到板子

測試模組：在src資料夾執行`uv run analysis.py`、`uv run storage.py`（內含 assert 測試）

## 7. 程式架構
| 檔案 | 功能 |
|---|---|
| src/main.py | 主程式：input() 驗證、`connect_with_retry()`遞迴重連、MQTT 訂閱/發布、印統計 |
| src/storage.py | CSV 寫入（with open + try/except） |
| src/analysis.py | JSON 解析、統計（平均/最小/最大），含 assert 測試 |
| esp32/main.py | 讀土壤/DHT11、控制 RGB LED、蜂鳴器、繼電器馬達，每 10 秒 publish |
| node-red/flow.json | mqtt in → json → change → 3 個 gauge、3 個折線圖、狀態與馬達文字 |

**為什麼用遞迴：**`connect_with_retry()`連線失敗時，等待時間加倍（1 → 2 → 4 → 8 秒）後呼叫自己再試一次。每一次重試都是「同樣的問題，只是次數加 1、等待時間加倍」，很適合用遞迴表達，終止條件是「連線成功」或「試滿 5 次」。

## 8. 已知問題與未來工作

**已知問題**
- 土壤感測器偶爾會在0%與高數值之間跳動（Dashboard 折線圖上會出現尖峰），推測是杜邦線接觸不良或探針沒有插穩。
- 馬達目前只要DRY就一直開，沒有「最長澆水時間」保護，水杯沒水時會空轉。
- 使用Port 1883（無TLS），帳密以明文傳輸；目前只把帳密從程式碼中移出（.gitignore），沒有加密。
- 沒有設定LWT，ESP32斷線時Dashboard只會停在最後一筆數字，不會顯示「離線」。
- DHT11偶爾讀取逾時（ETIMEDOUT），該筆溫濕度會送 null。

**未來工作**
- 雙向控制：從Dashboard按鈕發布指令topic，讓ESP32手動開關馬達或修改門檻。
- 加入LWT（遺囑訊息），裝置斷線時Dashboard顯示「離線」。
- 馬達加上最長運轉時間與冷卻時間，避免一直抽水。
- 長期紀錄：把CSV每日平均畫成圖，觀察多久要澆一次水。
- 做外殼或固定架，把電路收好並防水。

## 9. 參考資料與 AI 使用聲明

**參考資料**
- 課堂講義與老師提供的 MicroPython 範例（Wi-Fi、MQTT、DHT11、RGB LED、蜂鳴器）
- MicroPython 官方文件：https://docs.micropython.org/en/latest/esp32/quickref.html
- paho-mqtt 文件：https://eclipse.dev/paho/files/paho.mqtt.python/html/
- Node-RED Dashboard：https://flows.nodered.org/node/node-red-dashboard
- uv 文件：https://docs.astral.sh/uv/

**AI 使用聲明**
- 使用工具：Claude（Anthropic）
- 用在哪裡：
  - 除錯：MQTTException 2（CLIENT_ID 要用學號）、"Not authorized"（帳密問題）、繼電器接線、DHT11 讀取逾時等錯誤訊息的解讀
  - 產生草稿：電腦端`src/`程式的初版結構、ESP32整合版main.py草稿
  - 圖與文件：爆炸圖、系統架構圖、接線表、README與投影片初稿
- 我自己做的修改與驗證：
  - 實際接線、上傳程式到ESP32，逐一測試每個元件（土壤 → DHT11 → LED → 蜂鳴器 → MQTT → 繼電器馬達）
  - 量測土壤感測器在空氣（≈0）與水中（≈3350）的數值，自己校正換算範圍
  - 自己建立Node-RED flow與Dashboard，並在 Windows上用uv執行電腦端程式、對真實broker測試成功
  - 依照實際作品修改爆炸圖、確認接腳，逐行讀過程式，能說明每個函式的作用