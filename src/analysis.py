"""analysis.py：解析 MQTT 收到的 JSON，並計算統計值。"""

import json
from datetime import datetime


def parse_reading(payload):
    """把 MQTT 的 payload（bytes）轉成 dict；資料壞掉就回傳 None。"""
    try:
        data = json.loads(payload)
        soil = float(data["soil"])  # soil 一定要有，而且要是數字
    except (ValueError, KeyError, TypeError):
        print(f"[警告] 資料格式錯誤，略過：{payload!r}")
        return None
    return {
        "time": datetime.now().strftime("%H:%M:%S"),
        "soil": soil,
        "temp": data.get("temp"),  # DHT11 讀不到時是 None
        "hum": data.get("hum"),
        "state": data.get("state", "?"),
        "pump": data.get("pump", 0),
    }


def calc_stats(values):
    """計算平均、最小、最大值（跳過 None），沒有資料時回傳 None。"""
    valid = [v for v in values if v is not None]
    if not valid:
        return None
    return {"avg": sum(valid) / len(valid), "min": min(valid), "max": max(valid)}


if __name__ == "__main__":
    assert calc_stats([10, None, 30]) == {"avg": 20.0, "min": 10, "max": 30}
    assert calc_stats([None]) is None
    assert parse_reading(b'{"soil": 45, "temp": null}')["soil"] == 45
    assert parse_reading(b"hello") is None
    print("analysis.py 測試通過")
