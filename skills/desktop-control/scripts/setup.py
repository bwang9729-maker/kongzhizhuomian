"""Desktop-Control 環境安裝腳本
安裝 pyautogui, pywinauto, pillow 等桌面自動化依賴套件。
"""
import io
import json
import os
import subprocess
import sys

# 強制 UTF-8 輸出，避免 Windows GBK 編碼錯誤
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

PYTHON_EXE = r"D:\first--cc\python312\python.exe"
PACKAGES = ["pyautogui", "pywinauto", "pillow", "pyperclip"]


def run_pip():
    cmd = [PYTHON_EXE, "-m", "pip", "install", "--quiet"] + PACKAGES
    result = subprocess.run(cmd, capture_output=True, text=True)
    return result.returncode == 0, result.stderr


def verify_imports():
    results = {}
    for pkg in PACKAGES:
        import_name = {"pillow": "PIL", "pyperclip": "pyperclip"}.get(pkg, pkg)
        try:
            code = f"import {import_name}; print('OK')"
            r = subprocess.run(
                [PYTHON_EXE, "-c", code], capture_output=True, text=True, timeout=10
            )
            results[pkg] = r.returncode == 0 and "OK" in r.stdout
        except Exception:
            results[pkg] = False
    return results


def main():
    print("正在安裝 Desktop-Control 依賴套件...", file=sys.stderr)
    print(f"Python: {PYTHON_EXE}", file=sys.stderr)
    print(f"目標套件: {', '.join(PACKAGES)}", file=sys.stderr)

    ok, err = run_pip()
    if not ok:
        result = {"success": False, "error": "pip 安裝失敗", "details": err}
        print(json.dumps(result, ensure_ascii=False))
        sys.exit(2)

    print("驗證套件匯入...", file=sys.stderr)
    verified = verify_imports()
    all_ok = all(verified.values())

    result = {
        "success": all_ok,
        "python_path": PYTHON_EXE,
        "packages": verified,
    }
    if not all_ok:
        failed = [k for k, v in verified.items() if not v]
        result["failed"] = failed
        result["hint"] = f"以下套件無法匯入: {failed}，請手動檢查安裝"

    print(json.dumps(result, ensure_ascii=False, indent=2))
    sys.exit(0 if all_ok else 2)


if __name__ == "__main__":
    main()
