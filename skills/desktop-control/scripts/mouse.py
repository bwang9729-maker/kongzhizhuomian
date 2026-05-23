"""Desktop-Control 滑鼠控制工具
控制滑鼠移動、點擊、拖曳、捲動。
"""
import argparse
import io
import json
import sys

# 強制 UTF-8 輸出，避免 Windows GBK 編碼錯誤
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")


def validate_coords(x, y):
    import pyautogui

    sw, sh = pyautogui.size()
    if not (0 <= x < sw and 0 <= y < sh):
        return {
            "success": False,
            "error_code": "OUT_OF_BOUNDS",
            "error_message": f"座標 ({x}, {y}) 超出螢幕範圍 (0-{sw-1}, 0-{sh-1})",
        }
    return None


def cmd_position(args):
    import pyautogui

    x, y = pyautogui.position()
    sw, sh = pyautogui.size()
    return {
        "success": True,
        "action": "position",
        "x": x,
        "y": y,
        "screen_width": sw,
        "screen_height": sh,
    }


def cmd_move(args):
    import pyautogui

    err = validate_coords(args.x, args.y)
    if err:
        return err

    if args.dry_run:
        return {
            "success": True,
            "action": "move",
            "x": args.x,
            "y": args.y,
            "duration": args.duration,
            "relative": args.relative,
            "dry_run": True,
        }

    if args.relative:
        cur_x, cur_y = pyautogui.position()
        target_x = cur_x + args.x
        target_y = cur_y + args.y
    else:
        target_x, target_y = args.x, args.y

    err = validate_coords(target_x, target_y)
    if err:
        return err

    pyautogui.moveTo(target_x, target_y, duration=args.duration or 0.25)
    return {
        "success": True,
        "action": "move",
        "x": target_x,
        "y": target_y,
        "duration": args.duration,
    }


def cmd_click(args):
    import pyautogui

    x, y = args.x, args.y
    if x is not None and y is not None:
        err = validate_coords(x, y)
        if err:
            return err

    if args.dry_run:
        return {
            "success": True,
            "action": "click",
            "x": x,
            "y": y,
            "button": args.button,
            "clicks": args.clicks,
            "dry_run": True,
        }

    if x is not None and y is not None:
        pyautogui.click(x, y, clicks=args.clicks, button=args.button)
    else:
        pyautogui.click(clicks=args.clicks, button=args.button)

    return {
        "success": True,
        "action": "click",
        "x": x,
        "y": y,
        "button": args.button,
        "clicks": args.clicks,
    }


def cmd_doubleclick(args):
    import pyautogui

    x, y = args.x, args.y
    if x is not None and y is not None:
        err = validate_coords(x, y)
        if err:
            return err

    if args.dry_run:
        return {
            "success": True,
            "action": "doubleclick",
            "x": x,
            "y": y,
            "button": args.button,
            "dry_run": True,
        }

    if x is not None and y is not None:
        pyautogui.doubleClick(x, y, button=args.button)
    else:
        pyautogui.doubleClick(button=args.button)

    return {
        "success": True,
        "action": "doubleclick",
        "x": x,
        "y": y,
        "button": args.button,
    }


def cmd_drag(args):
    import pyautogui

    err = validate_coords(args.x1, args.y1)
    if err:
        return err
    err = validate_coords(args.x2, args.y2)
    if err:
        return err

    if args.dry_run:
        return {
            "success": True,
            "action": "drag",
            "from": {"x": args.x1, "y": args.y1},
            "to": {"x": args.x2, "y": args.y2},
            "duration": args.duration,
            "button": args.button,
            "dry_run": True,
        }

    pyautogui.moveTo(args.x1, args.y1)
    pyautogui.drag(
        args.x2 - args.x1,
        args.y2 - args.y1,
        duration=args.duration or 0.5,
        button=args.button,
    )
    return {
        "success": True,
        "action": "drag",
        "from": {"x": args.x1, "y": args.y1},
        "to": {"x": args.x2, "y": args.y2},
        "duration": args.duration,
    }


def cmd_scroll(args):
    import pyautogui

    if args.dry_run:
        return {
            "success": True,
            "action": "scroll",
            "amount": args.amount,
            "horizontal": args.horizontal,
            "dry_run": True,
        }

    if args.horizontal:
        pyautogui.hscroll(args.amount)
    else:
        pyautogui.scroll(args.amount)

    return {
        "success": True,
        "action": "scroll",
        "amount": args.amount,
        "horizontal": args.horizontal,
    }


def cmd_mousedown(args):
    import pyautogui

    x, y = args.x, args.y
    if x is not None and y is not None:
        err = validate_coords(x, y)
        if err:
            return err

    if args.dry_run:
        return {
            "success": True,
            "action": "mousedown",
            "x": x,
            "y": y,
            "button": args.button,
            "dry_run": True,
        }

    if x is not None and y is not None:
        pyautogui.moveTo(x, y)
    pyautogui.mouseDown(button=args.button)
    return {"success": True, "action": "mousedown", "x": x, "y": y, "button": args.button}


def cmd_mouseup(args):
    import pyautogui

    if args.dry_run:
        return {"success": True, "action": "mouseup", "button": args.button, "dry_run": True}

    pyautogui.mouseUp(button=args.button)
    return {"success": True, "action": "mouseup", "button": args.button}


COMMANDS = {
    "position": cmd_position,
    "move": cmd_move,
    "click": cmd_click,
    "doubleclick": cmd_doubleclick,
    "drag": cmd_drag,
    "scroll": cmd_scroll,
    "mousedown": cmd_mousedown,
    "mouseup": cmd_mouseup,
}


def main():
    parser = argparse.ArgumentParser(description="滑鼠控制工具")
    sub = parser.add_subparsers(dest="command", help="子命令")

    p_pos = sub.add_parser("position", help="取得目前滑鼠座標")

    p_move = sub.add_parser("move", help="移動滑鼠")
    p_move.add_argument("x", type=int, help="目標 X 座標（或相對位移量）")
    p_move.add_argument("y", type=int, help="目標 Y 座標（或相對位移量）")
    p_move.add_argument("--duration", type=float, default=0.25, help="移動時間（秒）")
    p_move.add_argument("--relative", action="store_true", help="使用相對位移")
    p_move.add_argument("--dry-run", action="store_true", help="預覽模式")

    p_click = sub.add_parser("click", help="點擊滑鼠")
    p_click.add_argument("--x", type=int, default=None, help="點擊 X 座標")
    p_click.add_argument("--y", type=int, default=None, help="點擊 Y 座標")
    p_click.add_argument("--button", default="left", choices=["left", "right", "middle"])
    p_click.add_argument("--clicks", type=int, default=1, help="點擊次數")
    p_click.add_argument("--dry-run", action="store_true", help="預覽模式")

    p_dbl = sub.add_parser("doubleclick", help="雙擊滑鼠")
    p_dbl.add_argument("--x", type=int, default=None)
    p_dbl.add_argument("--y", type=int, default=None)
    p_dbl.add_argument("--button", default="left", choices=["left", "right", "middle"])
    p_dbl.add_argument("--dry-run", action="store_true", help="預覽模式")

    p_drag = sub.add_parser("drag", help="拖曳滑鼠")
    p_drag.add_argument("x1", type=int, help="起始 X")
    p_drag.add_argument("y1", type=int, help="起始 Y")
    p_drag.add_argument("x2", type=int, help="目標 X")
    p_drag.add_argument("y2", type=int, help="目標 Y")
    p_drag.add_argument("--duration", type=float, default=0.5)
    p_drag.add_argument("--button", default="left", choices=["left", "right", "middle"])
    p_drag.add_argument("--dry-run", action="store_true", help="預覽模式")

    p_scroll = sub.add_parser("scroll", help="捲動")
    p_scroll.add_argument("amount", type=int, help="捲動量（正值向上、負值向下）")
    p_scroll.add_argument("--horizontal", action="store_true", help="水平捲動")
    p_scroll.add_argument("--dry-run", action="store_true", help="預覽模式")

    p_down = sub.add_parser("mousedown", help="按住滑鼠按鈕")
    p_down.add_argument("--x", type=int, default=None)
    p_down.add_argument("--y", type=int, default=None)
    p_down.add_argument("--button", default="left", choices=["left", "right", "middle"])
    p_down.add_argument("--dry-run", action="store_true", help="預覽模式")

    p_up = sub.add_parser("mouseup", help="放開滑鼠按鈕")
    p_up.add_argument("--button", default="left", choices=["left", "right", "middle"])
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
