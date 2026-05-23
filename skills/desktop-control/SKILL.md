---
name: desktop-control
description: >
  Windows 桌面自動化控制工具，讓 Claude 可以截取螢幕畫面、控制滑鼠與鍵盤、
  管理視窗。當使用者要求進行桌面操作時觸發，例如：打開應用程式、點擊按鈕、
  輸入文字、擷取螢幕截圖、切換視窗、自動化重複性桌面任務等。
  適用於瀏覽器以外的所有 Windows 桌面互動場景（瀏覽器操作請使用 OpenCLI 擴充功能）。
  Trigger keywords: 桌面, 螢幕截圖, 截圖, 滑鼠, 點擊, 鍵盤, 輸入, 視窗, 視窗切換,
  開啟應用程式, 桌面自動化, 螢幕解析度, 拖曳, 按鍵, 快捷鍵, 截取畫面。
dependencies:
  python: ">=3.11"
  pip:
    - pyautogui>=0.9.54
    - pywinauto>=0.6.8
    - pillow>=11.0.0
    - pyperclip>=1.8.0
env: {}
---
# Desktop-Control：Windows 桌面自動化

讓 Claude 能夠「看見」並「操作」你的 Windows 桌面——擷取螢幕畫面、移動滑鼠、點擊按鈕、輸入文字、管理視窗。

> **與 OpenCLI 的互補關係**：OpenCLI 擴充功能負責瀏覽器內部操作（網頁元素操控、表單填寫、頁面導航），Desktop-Control 負責瀏覽器以外的所有桌面操作（應用程式、檔案總管、系統設定等）。

## 前置準備

### 環境要求

- Windows 10+
- Python 3.11+（使用專案內嵌環境：`D:\first--cc\python312\python.exe`）

### 安裝依賴

首次使用前，執行安裝腳本：

```bash
"D:/first--cc/python312/python.exe" "D:/first--cc/skills/desktop-control/scripts/setup.py"
```

安裝完成後會輸出 JSON 報告，確認所有套件已就緒。

## 腳本總覽

| 腳本 | 用途 | 主要參數 |
|------|------|---------|
| `screenshot.py` | 擷取螢幕畫面 | `--output`, `--region`, `--monitor` |
| `mouse.py` | 控制滑鼠 | `position`, `move`, `click`, `doubleclick`, `drag`, `scroll` |
| `keyboard.py` | 控制鍵盤 | `type`, `press`, `hotkey`, `keydown`, `keyup` |
| `window.py` | 管理視窗 | `list`, `active`, `focus`, `minimize`, `maximize`, `close`, `resize`, `move`, `get-rect` |

**執行方式**（一律使用完整路徑）：
```bash
"D:/first--cc/python312/python.exe" "D:/first--cc/skills/desktop-control/scripts/<script>.py" <arguments>
```

## screenshot.py — 螢幕截圖

讓 Claude「看見」桌面。所有輸出為 JSON 格式。

### 參數

| 參數 | 類型 | 說明 |
|------|------|------|
| `--output`, `-o` | path | 輸出 PNG 檔案路徑（預設：`%TEMP%\claude_screenshot_{timestamp}.png`） |
| `--region`, `-r` | int×4 | 擷取區域：x y width height |
| `--monitor`, `-m` | int | 指定螢幕編號（1-based） |

### 使用範例

```bash
# 全螢幕截圖
"D:/first--cc/python312/python.exe" "D:/first--cc/skills/desktop-control/scripts/screenshot.py"

# 指定區域截圖
"D:/first--cc/python312/python.exe" "D:/first--cc/skills/desktop-control/scripts/screenshot.py" -r 0 0 500 300 -o D:/capture.png
```

## mouse.py — 滑鼠控制

控制滑鼠移動、點擊、拖曳和捲動。

### 子命令

| 子命令 | 語法 | 說明 |
|--------|------|------|
| `position` | `mouse.py position` | 取得目前滑鼠座標 |
| `move` | `mouse.py move X Y [--duration SEC] [--relative]` | 移動滑鼠 |
| `click` | `mouse.py click [--x X] [--y Y] [--button left/right/middle] [--clicks N]` | 點擊 |
| `doubleclick` | `mouse.py doubleclick [--x X] [--y Y] [--button left/right/middle]` | 雙擊 |
| `drag` | `mouse.py drag X1 Y1 X2 Y2 [--duration SEC] [--button left/right]` | 拖曳 |
| `scroll` | `mouse.py scroll AMOUNT [--horizontal]` | 捲動（正值向上） |
| `mousedown` | `mouse.py mousedown [--x X] [--y Y] [--button left/right/middle]` | 按住 |
| `mouseup` | `mouse.py mouseup [--button left/right/middle]` | 放開 |

### 使用範例

```bash
# 查詢滑鼠位置
"D:/first--cc/python312/python.exe" "D:/first--cc/skills/desktop-control/scripts/mouse.py" position

# 移動到 (500, 300) 並點擊
"D:/first--cc/python312/python.exe" "D:/first--cc/skills/desktop-control/scripts/mouse.py" move 500 300
"D:/first--cc/python312/python.exe" "D:/first--cc/skills/desktop-control/scripts/mouse.py" click

# 在 (800, 600) 處右鍵點擊
"D:/first--cc/python312/python.exe" "D:/first--cc/skills/desktop-control/scripts/mouse.py" click --x 800 --y 600 --button right

# 預覽模式（不實際執行，僅輸出將會做什麼）
"D:/first--cc/python312/python.exe" "D:/first--cc/skills/desktop-control/scripts/mouse.py" click --x 100 --y 200 --dry-run
```

**安全機制**：pyautogui 的 FAILSAFE 永遠啟用——將滑鼠移到螢幕左上角 (0, 0) 會立即中止所有操作。

## keyboard.py — 鍵盤控制

輸入文字、按下按鍵組合。

### 子命令

| 子命令 | 語法 | 說明 |
|--------|------|------|
| `type` | `keyboard.py type "文字" [--interval SEC]` | 輸入文字（支援中文，透過剪貼簿） |
| `press` | `keyboard.py press KEY [--modifiers MOD1,MOD2]` | 按下修飾鍵組合 |
| `hotkey` | `keyboard.py hotkey "ctrl+shift+esc"` | 按下快捷鍵組合 |
| `keydown` | `keyboard.py keydown KEY` | 按住某鍵不放 |
| `keyup` | `keyboard.py keyup KEY` | 放開某鍵 |

### 使用範例

```bash
# 輸入中文文字
"D:/first--cc/python312/python.exe" "D:/first--cc/skills/desktop-control/scripts/keyboard.py" type "你好，世界！"

# 按下 Ctrl+C
"D:/first--cc/python312/python.exe" "D:/first--cc/skills/desktop-control/scripts/keyboard.py" hotkey "ctrl+c"

# 按下 Ctrl+Shift+Esc（開啟工作管理員）
"D:/first--cc/python312/python.exe" "D:/first--cc/skills/desktop-control/scripts/keyboard.py" hotkey "ctrl+shift+esc"

# 按 Enter 鍵
"D:/first--cc/python312/python.exe" "D:/first--cc/skills/desktop-control/scripts/keyboard.py" press enter

# 預覽模式
"D:/first--cc/python312/python.exe" "D:/first--cc/skills/desktop-control/scripts/keyboard.py" type "測試" --dry-run
```

特殊按鍵完整列表請參閱 `references/key-codes.md`。

## window.py — 視窗管理

列出、查詢、操控 Windows 桌面視窗。

### 子命令

| 子命令 | 語法 | 說明 |
|--------|------|------|
| `list` | `window.py list [--title-filter STR] [--visible-only] [--limit N]` | 列出視窗 |
| `active` | `window.py active` | 取得作用中視窗 |
| `focus` | `window.py focus --title STR` | 聚焦視窗 |
| `minimize` | `window.py minimize --title STR` | 最小化視窗 |
| `maximize` | `window.py maximize --title STR` | 最大化視窗 |
| `restore` | `window.py restore --title STR` | 還原視窗 |
| `close` | `window.py close --title STR` | 關閉視窗 |
| `resize` | `window.py resize --title STR --width W --height H` | 調整視窗大小 |
| `move` | `window.py move --title STR --x X --y Y` | 移動視窗位置 |
| `get-rect` | `window.py get-rect --title STR` | 取得視窗座標與尺寸 |

### 使用範例

```bash
# 列出所有可見視窗
"D:/first--cc/python312/python.exe" "D:/first--cc/skills/desktop-control/scripts/window.py" list --visible-only

# 尋找特定應用程式的視窗
"D:/first--cc/python312/python.exe" "D:/first--cc/skills/desktop-control/scripts/window.py" list --title-filter "VS Code"

# 聚焦到記事本
"D:/first--cc/python312/python.exe" "D:/first--cc/skills/desktop-control/scripts/window.py" focus --title "記事本"

# 將視窗移到螢幕左半邊
"D:/first--cc/python312/python.exe" "D:/first--cc/skills/desktop-control/scripts/window.py" move --title "記事本" --x 0 --y 0
"D:/first--cc/python312/python.exe" "D:/first--cc/skills/desktop-control/scripts/window.py" resize --title "記事本" --width 960 --height 1080

# 取得作用中視窗資訊
"D:/first--cc/python312/python.exe" "D:/first--cc/skills/desktop-control/scripts/window.py" active
```

當有多個視窗匹配 `--title` 時，會回傳候選列表，請使用更精確的標題或改用 `--pid`/`--handle`。

## 典型工作流

### 工作流 1：開啟應用程式並操作

```
1. Bash 執行 start notepad.exe
2. screenshot.py → 確認視窗已開啟
3. window.py focus --title "記事本"
4. keyboard.py type "Hello World"
5. screenshot.py --region <記事本區域> → 確認文字已輸入
```

### 工作流 2：查看桌面後點擊特定位置

```
1. screenshot.py → 擷取全螢幕
2. （Claude 分析截圖，找到目標按鈕的座標）
3. mouse.py click --x 500 --y 300
4. screenshot.py → 確認操作結果
```

### 工作流 3：整理多個視窗

```
1. window.py list --visible-only → 取得所有視窗資訊
2. window.py move --title "A" --x 0 --y 0
3. window.py resize --title "A" --width 960 --height 1080
4. window.py move --title "B" --x 960 --y 0
5. window.py resize --title "B" --width 960 --height 1080
```

## 安全守則

### Claude 必須遵守的規則

1. **截圖操作是安全的**，可以自由執行
2. **查詢操作**（視窗列表、滑鼠位置）是安全的，可以自由執行
3. **鍵盤輸入**：僅在收到使用者明確文字時執行
4. **滑鼠點擊**：需在截圖確認後執行，使用 `--dry-run` 先預覽
5. **視窗關閉操作**：必須先取得使用者確認（尤其是 `--force`）
6. **FAILSAFE 機制不可關閉**（滑鼠移到左上角會立即中止）
7. **禁止操作**：
   - 不得用於繞過系統安全機制（UAC 提示、管理員權限對話框）
   - 不得用於自動化違反服務條款的平台操作
   - 不得在未明確告知的情況下修改系統設定

### 需要使用者確認的敏感操作

- 點擊「刪除」、「格式化」、「解除安裝」等破壞性按鈕
- 關閉未儲存文件的應用程式（`window.py close`）
- 修改系統設定（控制台、登錄編輯器等）
- 連續快速點擊或大量輸入

### FAILSAFE 緊急中止

在任何滑鼠操作過程中，將滑鼠**快速移到螢幕左上角 (0, 0)** 即可立即中止操作。這是 pyautogui 的內建安全機制，所有腳本都保持此功能啟用。

## 輸出格式

所有腳本的 stdout 輸出為 JSON，stderr 輸出為人類可讀的進度訊息：

```json
// 成功
{"success": true, "action": "click", "x": 500, "y": 300, "button": "left"}

// 失敗
{"success": false, "error_code": "OUT_OF_BOUNDS", "error_message": "座標 (5000, 300) 超出螢幕範圍"}
```

## 疑難排解

| 問題 | 解決方案 |
|------|---------|
| `ImportError: No module named 'pyautogui'` | 執行 `setup.py` 安裝依賴 |
| 中文輸入變成亂碼 | 確認 pyperclip 已安裝，重新執行 `setup.py` |
| 視窗操作失敗（UWP 應用） | pywinauto 對 UWP 應用支援有限，嘗試使用滑鼠/鍵盤替代 |
| 高 DPI 螢幕座標不準 | 使用 `mouse.py position` 確認實際座標，再進行操作 |
| `MULTIPLE_MATCHES` 錯誤 | 使用更精確的 `--title` 或改用 `--pid`/`--handle` |
| `OUT_OF_BOUNDS` 錯誤 | 先用 `mouse.py position` 確認螢幕範圍，再調整座標 |
