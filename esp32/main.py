import network, time, json, dht
from machine import Pin, ADC, PWM
from umqtt.simple import MQTTClient
from wifi_config import WIFI_SSID, WIFI_PASSWD, MQTT_USER, MQTT_PW

# ---Settings--- #
STUDENT_ID = "D1546883"
MQTT_BROKER = "mqtt.clearsky.idv.tw"
MQTT_PORT = 1883
CLIENT_ID = STUDENT_ID.encode()
TOPIC = (STUDENT_ID + "/aita/esp32/plant").encode()
INTERVAL = 10

# ---Pins--- #
sensor = dht.DHT11(Pin(4))
soil = ADC(Pin(34))
soil.atten(ADC.ATTN_11DB)
soil.width(ADC.WIDTH_12BIT)
r = Pin(23, Pin.OUT)
g = Pin(22, Pin.OUT)
b = Pin(21, Pin.OUT)
BUZZER_PIN = 25
Pin(BUZZER_PIN, Pin.OUT).value(1)   # 低電平觸發，先靜音
relay = Pin(18, Pin.OUT)            # ★新增：繼電器（高電位觸發，1=開）
relay.value(0)                      # ★新增：開機先關閉馬達

# ---Calibration--- #
DRY_RAW = 0
WET_RAW = 3350
DRY_TH = 30
WARN_TH = 50

def color(rv, gv, bv):
    """設定 RGB LED 顏色"""
    r.value(rv); g.value(gv); b.value(bv)

def to_percent(raw):
    """把土壤原始值換算成 0~100%"""
    pct = (raw - DRY_RAW) * 100 // (WET_RAW - DRY_RAW)
    return max(0, min(100, pct))

def beep(freq=440, duration=0.3, volume=900):
    """響一聲提示音"""
    bz = PWM(Pin(BUZZER_PIN))
    bz.freq(freq)
    bz.duty(volume)
    time.sleep(duration)
    bz.deinit()
    Pin(BUZZER_PIN, Pin.OUT).value(1)

def classify(pct):
    """依土壤濕度回傳狀態並切換燈號"""
    if pct < DRY_TH:
        color(1, 0, 0); return "DRY"
    elif pct < WARN_TH:
        color(1, 1, 0); return "WARN"
    else:
        color(0, 1, 0); return "OK"

def wifi_connect():
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    if not wlan.isconnected():
        wlan.connect(WIFI_SSID, WIFI_PASSWD)
        for _ in range(20):
            if wlan.isconnected():
                break
            time.sleep(1)
    if not wlan.isconnected():
        raise RuntimeError("Wi-Fi connect failed")
    print("Wi-Fi IP:", wlan.ifconfig()[0])

def mqtt_connect():
    c = MQTTClient(CLIENT_ID, MQTT_BROKER, port=MQTT_PORT,
                   user=MQTT_USER, password=MQTT_PW, keepalive=60)
    c.connect()
    print("MQTT connected:", MQTT_BROKER)
    return c

def main():
    wifi_connect()
    client = mqtt_connect()
    last_state = None
    while True:
        # 1. Read sensors
        try:
            sensor.measure()
            t = sensor.temperature()
            h = sensor.humidity()
        except OSError as e:
            print("DHT11 read error:", e)
            t, h = None, None
        soil_pct = to_percent(soil.read())

        # 2. LED + buzzer
        state = classify(soil_pct)
        if state == "DRY" and last_state != "DRY":
            beep()
        last_state = state

        # 3. Pump  ★新增：太乾就開馬達，否則關閉
        if state == "DRY":
            relay.value(1)
        else:
            relay.value(0)

        # 4. Publish  ★新增 "pump" 欄位
        payload = json.dumps({"soil": soil_pct, "temp": t,
                              "hum": h, "state": state,
                              "pump": relay.value()})
        try:
            client.publish(TOPIC, payload)
            print("Published:", payload)
        except OSError as e:
            print("MQTT error, reconnecting:", e)
            try:
                client.disconnect()
            except Exception:
                pass
            time.sleep(5)
            try:
                wifi_connect()
                client = mqtt_connect()
            except Exception as e2:
                print("Reconnect failed:", e2)

        time.sleep(INTERVAL)

main()