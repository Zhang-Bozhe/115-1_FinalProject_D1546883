"""storage.py：把感測資料存進 CSV 檔。"""

import csv
import os

FIELDNAMES = ["time", "soil", "temp", "hum", "state", "pump"]


def save_reading(path, reading):
    """把一筆讀數（dict）加到 CSV 最後面，成功回傳 True，失敗回傳 False。"""
    try:
        need_header = not os.path.exists(path)  # 新檔案要先寫標題列
        with open(path, "a", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
            if need_header:
                writer.writeheader()
            writer.writerow(reading)
        return True
    except OSError as e:  # 例如檔案正被 Excel 開著
        print(f"[錯誤] 寫入 CSV 失敗：{e}")
        return False


if __name__ == "__main__":
    ok = save_reading("test.csv", {"time": "10:00", "soil": 30, "temp": 25,
                                   "hum": 60, "state": "DRY", "pump": 1})
    assert ok is True
    os.remove("test.csv")
    print("storage.py 測試通過")
