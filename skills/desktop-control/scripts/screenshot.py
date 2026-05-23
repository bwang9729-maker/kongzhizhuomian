"""Desktop-Control 螢幕截圖工具
截取全螢幕或指定區域的畫面，輸出為 PNG 檔案。
"""
import argparse
import io
import json
import os
import sys
import time

# 強制 UTF-8 輸出，避免 Windows GBK 編碼錯誤
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")


def take_screenshot(output=None, region=None, monitor=None):
    import pyautogui
    from PIL import Image

    # 螢幕資訊
    screen_w, screen_h = pyautogui.size()

    # 擷取畫面
    img = pyautogui.screenshot()

    # 若指定螢幕編號（簡化處理：使用 region 近似）
    if monitor is not None and monitor > 1:
        # 假設水平排列的多螢幕
        offset_x = (monitor - 1) * screen_w
        if offset_x >= img.width:
            return {
                "success": False,
                "error_code": "INVALID_MONITOR",
                "error_message": f"螢幕編號 {monitor} 超出範圍，總寬度為 {img.width}px",
            }
        # 無法準確知道其他螢幕的解析度，使用相同尺寸近似
        right_edge = min(offset_x + screen_w, img.width)
        img = img.crop((offset_x, 0, right_edge, screen_h))
    elif region:
        try:
            x, y, w, h = region
            img = img.crop((x, y, x + w, y + h))
        except Exception as e:
            return {
                "success": False,
                "error_code": "INVALID_REGION",
                "error_message": f"區域參數無效: {e}",
            }

    # 決定輸出路徑
    if not output:
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        temp_dir = os.environ.get("TEMP", os.path.expanduser("~"))
        output = os.path.join(temp_dir, f"claude_screenshot_{timestamp}.png")

    # 確保目錄存在
    os.makedirs(os.path.dirname(output) or ".", exist_ok=True)

    img.save(output, "PNG")
    file_size = os.path.getsize(output)

    return {
        "success": True,
        "path": os.path.abspath(output),
        "width": img.width,
        "height": img.height,
        "size_bytes": file_size,
        "format": "PNG",
        "screen_width": screen_w,
        "screen_height": screen_h,
    }


def main():
    parser = argparse.ArgumentParser(description="截取螢幕畫面")
    parser.add_argument("--output", "-o", type=str, default=None, help="輸出 PNG 檔案路徑")
    parser.add_argument(
        "--region", "-r", type=int, nargs=4, metavar=("X", "Y", "W", "H"), help="擷取區域 (x y width height)"
    )
    parser.add_argument("--monitor", "-m", type=int, default=None, help="指定螢幕編號 (1-based)")
    args = parser.parse_args()

    result = take_screenshot(
        output=args.output, region=args.region, monitor=args.monitor
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))

    if not result["success"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
