"""Desktop-Control 視窗管理工具
列出、查詢、操控 Windows 桌面視窗。
"""
import argparse
import io
import json
import re
import sys

# 強制 UTF-8 輸出，避免 Windows GBK 編碼錯誤
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")


def get_desktop():
    from pywinauto import Desktop

    return Desktop(backend="uia")


def window_to_dict(w):
    try:
        rect = w.rectangle()
        return {
            "title": w.window_text() or "",
            "pid": w.process_id(),
            "handle": w.handle,
            "class_name": w.class_name() or "",
            "rect": {
                "x": rect.left,
                "y": rect.top,
                "width": rect.width(),
                "height": rect.height(),
            },
            "is_visible": w.is_visible(),
            "is_minimized": w.is_minimized(),
            "is_maximized": w.is_maximized(),
            "is_active": w.is_active() if hasattr(w, "is_active") else False,
        }
    except Exception:
        return None


def find_windows(title_filter=None, visible_only=False, limit=50):
    desktop = get_desktop()
    results = []
    for w in desktop.windows():
        if len(results) >= limit:
            break
        info = window_to_dict(w)
        if info is None:
            continue
        if not info["title"]:
            continue
        if visible_only and not info["is_visible"]:
            continue
        if title_filter:
            try:
                if title_filter.lower() not in info["title"].lower():
                    continue
            except Exception:
                continue
        results.append(info)
    return results


def find_by_title(title_filter):
    windows = find_windows(title_filter=title_filter)
    return windows


def find_by_pid(pid):
    try:
        pid = int(pid)
    except ValueError:
        return []
    windows = find_windows()
    return [w for w in windows if w["pid"] == pid]


def find_by_handle(handle):
    try:
        handle = int(handle)
    except ValueError:
        return []
    windows = find_windows()
    return [w for w in windows if w["handle"] == handle]


def find_and_act(title, pid, handle, action_fn):
    if handle:
        candidates = find_by_handle(handle)
    elif pid:
        candidates = find_by_pid(pid)
    elif title:
        candidates = find_by_title(title)
    else:
        return {
            "success": False,
            "error_code": "NO_TARGET",
            "error_message": "請指定 --title、--pid 或 --handle",
        }

    if len(candidates) == 0:
        return {
            "success": False,
            "error_code": "WINDOW_NOT_FOUND",
            "error_message": f"找不到匹配的視窗",
        }

    if len(candidates) > 1:
        return {
            "success": False,
            "error_code": "MULTIPLE_MATCHES",
            "matched_count": len(candidates),
            "candidates": candidates[:15],
            "hint": "請使用更精確的 --title 或使用 --pid/--handle 來指定",
        }

    try:
        result = action_fn(candidates[0])
        if result is None:
            result = {}
        result["success"] = True
        result["window"] = candidates[0]
        return result
    except Exception as e:
        return {
            "success": False,
            "error_code": type(e).__name__,
            "error_message": str(e),
            "window": candidates[0],
        }


def cmd_list(args):
    windows = find_windows(
        title_filter=args.title_filter,
        visible_only=args.visible_only,
        limit=args.limit or 50,
    )
    result = {
        "success": True,
        "action": "list",
        "count": len(windows),
        "windows": windows,
    }
    print(json.dumps(result, ensure_ascii=False))
    return 0


def cmd_active(args):
    from pywinauto import Desktop

    desktop = Desktop(backend="uia")
    try:
        active = desktop.window(active_only=True)
        if active:
            info = window_to_dict(active)
            if info:
                # 嘗試取得執行檔名稱
                try:
                    import win32process
                    import win32api

                    h_process = win32api.OpenProcess(0x0400 | 0x0010, False, info["pid"])
                    exe_path = win32process.GetModuleFileNameEx(h_process, 0)
                    win32api.CloseHandle(h_process)
                    info["executable"] = exe_path
                except Exception:
                    info["executable"] = None

                result = {"success": True, "action": "active", **info}
                print(json.dumps(result, ensure_ascii=False))
                return 0

        print(
            json.dumps(
                {
                    "success": False,
                    "error_code": "NO_ACTIVE_WINDOW",
                    "error_message": "無法取得作用中視窗",
                },
                ensure_ascii=False,
            )
        )
        return 1
    except Exception as e:
        print(
            json.dumps(
                {"success": False, "error_code": type(e).__name__, "error_message": str(e)},
                ensure_ascii=False,
            )
        )
        return 1


def _act_focus(win_info):
    from pywinauto import Desktop

    desktop = Desktop(backend="uia")
    w = desktop.window(handle=win_info["handle"])
    w.set_focus()
    return {"action": "focus"}


def _act_minimize(win_info):
    from pywinauto import Desktop

    desktop = Desktop(backend="uia")
    w = desktop.window(handle=win_info["handle"])
    w.minimize()
    return {"action": "minimize"}


def _act_maximize(win_info):
    from pywinauto import Desktop

    desktop = Desktop(backend="uia")
    w = desktop.window(handle=win_info["handle"])
    w.maximize()
    return {"action": "maximize"}


def _act_restore(win_info):
    from pywinauto import Desktop

    desktop = Desktop(backend="uia")
    w = desktop.window(handle=win_info["handle"])
    w.restore()
    return {"action": "restore"}


def _act_close(win_info):
    from pywinauto import Desktop

    desktop = Desktop(backend="uia")
    w = desktop.window(handle=win_info["handle"])
    w.close()
    return {"action": "close"}


def _act_resize(win_info, width, height):
    from pywinauto import Desktop

    desktop = Desktop(backend="uia")
    w = desktop.window(handle=win_info["handle"])
    rect = w.rectangle()
    w.move_window(rect.left, rect.top, width, height)
    return {"action": "resize", "width": width, "height": height}


def _act_move(win_info, x, y):
    from pywinauto import Desktop

    desktop = Desktop(backend="uia")
    w = desktop.window(handle=win_info["handle"])
    rect = w.rectangle()
    w.move_window(x, y, rect.width(), rect.height())
    return {"action": "move", "x": x, "y": y}


def _act_get_rect(win_info):
    return {
        "action": "get-rect",
        "rect": win_info["rect"],
    }


ACTIONS = {
    "focus": lambda info, args: _act_focus(info),
    "minimize": lambda info, args: _act_minimize(info),
    "maximize": lambda info, args: _act_maximize(info),
    "restore": lambda info, args: _act_restore(info),
    "close": lambda info, args: _act_close(info),
    "resize": lambda info, args: _act_resize(info, args.width, args.height),
    "move": lambda info, args: _act_move(info, args.x, args.y),
    "get-rect": lambda info, args: _act_get_rect(info),
}


def main():
    parser = argparse.ArgumentParser(description="Windows 視窗管理工具")
    sub = parser.add_subparsers(dest="command", help="子命令")

    # list
    p_list = sub.add_parser("list", help="列出所有視窗")
    p_list.add_argument("--title-filter", "-t", type=str, default=None, help="標題過濾（子字串模糊搜尋）")
    p_list.add_argument("--visible-only", action="store_true", help="僅顯示可見視窗")
    p_list.add_argument("--limit", type=int, default=50, help="最大顯示數量")

    # active
    sub.add_parser("active", help="取得目前作用中視窗資訊")

    # 需要指定目標的子命令
    for cmd_name in ["focus", "minimize", "maximize", "restore", "close"]:
        p = sub.add_parser(cmd_name, help=f"{cmd_name} 視窗")
        p.add_argument("--title", "-t", type=str, default=None, help="視窗標題（子字串模糊搜尋）")
        p.add_argument("--pid", type=int, default=None, help="處理序 ID")
        p.add_argument("--handle", type=int, default=None, help="視窗控制代碼")

    # 為 close 子命令加上 --force
    sub.choices["close"].add_argument("--force", action="store_true", help="強制關閉（不儲存）")

    p_resize = sub.add_parser("resize", help="調整視窗大小")
    p_resize.add_argument("--title", "-t", type=str, default=None, help="視窗標題")
    p_resize.add_argument("--pid", type=int, default=None)
    p_resize.add_argument("--handle", type=int, default=None)
    p_resize.add_argument("--width", type=int, required=True, help="新寬度")
    p_resize.add_argument("--height", type=int, required=True, help="新高度")

    p_move = sub.add_parser("move", help="移動視窗")
    p_move.add_argument("--title", "-t", type=str, default=None)
    p_move.add_argument("--pid", type=int, default=None)
    p_move.add_argument("--handle", type=int, default=None)
    p_move.add_argument("--x", type=int, required=True, help="新 X 座標")
    p_move.add_argument("--y", type=int, required=True, help="新 Y 座標")

    p_rect = sub.add_parser("get-rect", help="取得視窗位置與大小")
    p_rect.add_argument("--title", "-t", type=str, default=None)
    p_rect.add_argument("--pid", type=int, default=None)
    p_rect.add_argument("--handle", type=int, default=None)

    args = parser.parse_args()

    if args.command is None:
        parser.print_help()
        sys.exit(1)

    if args.command == "list":
        sys.exit(cmd_list(args))

    if args.command == "active":
        sys.exit(cmd_active(args))

    action_fn = ACTIONS.get(args.command)
    result = find_and_act(
        title=getattr(args, "title", None),
        pid=getattr(args, "pid", None),
        handle=getattr(args, "handle", None),
        action_fn=lambda info: action_fn(info, args),
    )

    print(json.dumps(result, ensure_ascii=False, indent=2))
    if not result.get("success"):
        sys.exit(1)


if __name__ == "__main__":
    main()
