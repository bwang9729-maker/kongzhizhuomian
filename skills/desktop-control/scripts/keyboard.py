"""Desktop-Control 鍵盤控制工具
輸入文字、按下按鍵、組合鍵。
中文等非 ASCII 文字會透過剪貼簿繞過輸入。
"""
import argparse
import ctypes
import io
import json
import sys
from ctypes import wintypes

# 強制 UTF-8 輸出，避免 Windows GBK 編碼錯誤
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")


def set_clipboard(text: str):
    """使用 Windows API 設定剪貼簿內容（支援 Unicode）。"""
    CF_UNICODETEXT = 13
    GMEM_MOVEABLE = 0x0002

    user32 = ctypes.windll.user32
    kernel32 = ctypes.windll.kernel32

    for _ in range(5):
        if user32.OpenClipboard(0):
            break
    else:
        raise RuntimeError("無法開啟剪貼簿")

    try:
        user32.EmptyClipboard()
        size = (len(text) + 1) * ctypes.sizeof(wintypes.WCHAR)
        h_mem = kernel32.GlobalAlloc(GMEM_MOVEABLE, size)
        if not h_mem:
            raise MemoryError("GlobalAlloc 失敗")

        ptr = kernel32.GlobalLock(h_mem)
        if not ptr:
            kernel32.GlobalFree(h_mem)
            raise RuntimeError("GlobalLock 失敗")

        ctypes.cdll.msvcrt.wcscpy(ctypes.c_wchar_p(ptr), text)
        kernel32.GlobalUnlock(h_mem)

        if not user32.SetClipboardData(CF_UNICODETEXT, h_mem):
            kernel32.GlobalFree(h_mem)
            raise RuntimeError("SetClipboardData 失敗")
    finally:
        user32.CloseClipboard()


def is_ascii(text: str) -> bool:
    return all(ord(c) < 128 for c in text)


def cmd_type(args):
    import pyautogui

    text = args.text

    if args.dry_run:
        return {
            "success": True,
            "action": "type",
            "text": text,
            "length": len(text),
            "method": "clipboard" if not is_ascii(text) else "typewrite",
            "dry_run": True,
        }

    if is_ascii(text):
        pyautogui.typewrite(text, interval=args.interval or 0.02)
    else:
        set_clipboard(text)
        pyautogui.hotkey("ctrl", "v")

    return {
        "success": True,
        "action": "type",
        "text": text,
        "length": len(text),
        "method": "clipboard" if not is_ascii(text) else "typewrite",
    }


def cmd_press(args):
    import pyautogui

    keys = args.key
    if args.modifiers:
        modifiers = [m.lower() for m in args.modifiers.split(",")]
        keys = modifiers + [keys]

    if args.dry_run:
        return {"success": True, "action": "press", "keys": keys, "dry_run": True}

    pyautogui.hotkey(*keys)
    return {"success": True, "action": "press", "keys": keys}


def cmd_hotkey(args):
    import pyautogui

    combo = [k.strip().lower() for k in args.combo.split("+")]
    if args.dry_run:
        return {"success": True, "action": "hotkey", "combo": combo, "dry_run": True}

    pyautogui.hotkey(*combo)
    return {"success": True, "action": "hotkey", "combo": combo}


def cmd_keydown(args):
    import pyautogui

    if args.dry_run:
        return {"success": True, "action": "keydown", "key": args.key, "dry_run": True}

    pyautogui.keyDown(args.key.lower())
    return {"success": True, "action": "keydown", "key": args.key.lower()}


def cmd_keyup(args):
    import pyautogui

    if args.dry_run:
        return {"success": True, "action": "keyup", "key": args.key, "dry_run": True}

    pyautogui.keyUp(args.key.lower())
    return {"success": True, "action": "keyup", "key": args.key.lower()}


COMMANDS = {
    "type": cmd_type,
    "press": cmd_press,
    "hotkey": cmd_hotkey,
    "keydown": cmd_keydown,
    "keyup": cmd_keyup,
}


def main():
    parser = argparse.ArgumentParser(description="鍵盤控制工具")
    sub = parser.add_subparsers(dest="command", help="子命令")

    p_type = sub.add_parser("type", help="輸入文字（支援中文，透過剪貼簿）")
    p_type.add_argument("text", type=str, help="要輸入的文字")
    p_type.add_argument("--interval", type=float, default=None, help="每個字元的間隔（秒，僅 ASCII 模式）")
    p_type.add_argument("--dry-run", action="store_true", help="預覽模式")

    p_press = sub.add_parser("press", help="按下修飾鍵組合")
    p_press.add_argument("key", type=str, help="主要按鍵（如 'a', 'enter', 'f1'）")
    p_press.add_argument("--modifiers", type=str, default=None, help="修飾鍵，逗號分隔（如 ctrl,shift）")
    p_press.add_argument("--dry-run", action="store_true", help="預覽模式")

    p_hotkey = sub.add_parser("hotkey", help="按下快捷鍵組合")
    p_hotkey.add_argument("combo", type=str, help="快捷鍵組合（如 ctrl+shift+esc, ctrl+c）")
    p_hotkey.add_argument("--dry-run", action="store_true", help="預覽模式")

    p_down = sub.add_parser("keydown", help="按住某鍵不放")
    p_down.add_argument("key", type=str, help="按鍵名稱")
    p_down.add_argument("--dry-run", action="store_true", help="預覽模式")

    p_up = sub.add_parser("keyup", help="放開某鍵")
    p_up.add_argument("key", type=str, help="按鍵名稱")
    p_up.add_argument("--dry-run", action="store_true", help="預覽模式")

    args = parser.parse_args()
    if args.command is None:
        parser.print_help()
        sys.exit(1)

    handler = COMMANDS.get(args.command)
    try:
        result = handler(args)
    except Exception as e:
        result = {"success": False, "error_code": type(e).__name__, "error_message": str(e)}

    print(json.dumps(result, ensure_ascii=False))

    if not result.get("success"):
        sys.exit(1)


if __name__ == "__main__":
    main()
