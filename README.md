# PDF 分段檔合併工具

這是一個使用 Python `Tkinter` 製作的桌面小工具，用來把被拆成多段的 PDF 檔合併回單一檔案。

支援的分段檔命名格式如下：

```text
檔名.pdf.1
檔名.pdf.2
檔名.pdf.3
```

你只需要選擇其中任一個分段檔，例如 `檔名.pdf.1` 或 `檔名.pdf.2`，按下 `Transform` 後，程式會自動尋找同組分段檔並合併成：

```text
檔名_merged.pdf
```

## 功能特色

- 圖形化介面，不需要手動輸入指令
- 可選擇任一分段檔，不限定一定要選 `.1`
- 自動檢查分段檔是否從 `.1` 開始且編號連續
- 輸出檔案會建立在原始分段檔所在資料夾
- 若輸出檔已存在，會先詢問是否覆蓋
- 支援中文檔名與含空白的路徑

## 檔案說明

- [pdf_split_merger_gui.py](/C:/Users/USER/Documents/Codex/2026-05-15/files-mentioned-by-the-user-1/pdf_split_merger_gui.py)：主程式
- [Merge-SplitFile.ps1](/C:/Users/USER/Documents/Codex/2026-05-15/files-mentioned-by-the-user-1/Merge-SplitFile.ps1)：先前的 PowerShell 合併工具

## 使用需求

- Windows
- 已安裝 Python 3
- Python 安裝時建議勾選加入 PATH，或至少能使用 `py` 啟動器

如果你的電腦無法執行 `python`，但可以執行 `py`，也可以正常啟動本工具。

## 如何啟動

在 PowerShell 中切換到此資料夾後，執行：

```powershell
py .\pdf_split_merger_gui.py
```

如果你的環境有 `python` 指令，也可以用：

```powershell
python .\pdf_split_merger_gui.py
```

## 操作方式

1. 執行程式後，會看到一個簡單視窗。
2. 按下 `Input` 按鈕。
3. 在檔案總管中選擇任一個分段檔，例如：

```text
C:\Users\USER\Downloads\檔名.pdf.2
```

4. 按下 `Transform`。
5. 程式會自動尋找同資料夾內的：

```text
檔名.pdf.1
檔名.pdf.2
檔名.pdf.3
...
```

6. 若檢查通過，會輸出：

```text
檔名_merged.pdf
```

## 命名規則

本工具預設分段檔遵循以下規則：

- 檔名尾端必須是 `.數字`
- 編號必須從 `.1` 開始
- 編號必須連續，例如 `.1 .2 .3`

正確範例：

```text
report.pdf.1
report.pdf.2
report.pdf.3
```

錯誤範例：

```text
report.pdf.part1
report1.pdf
report.pdf.2   ← 缺少 .1
report.pdf.1
report.pdf.3   ← 缺少 .2
```

## 輸出規則

- 若原始基底檔名是 `report.pdf`
  - 輸出為 `report_merged.pdf`
- 若原始基底檔名不是 `.pdf` 結尾
  - 輸出為 `原檔名_merged.pdf`

例如：

```text
sample.bin.1
sample.bin.2
```

會輸出：

```text
sample.bin_merged.pdf
```

## 常見錯誤

### 1. 沒有先選檔案

如果直接按 `Transform`，程式會提示你先選擇分段檔。

### 2. 選到的不是分段檔

如果你選到一般 PDF 或其他不是 `檔名.數字` 格式的檔案，程式會提示格式不正確。

### 3. 缺少 `.1`

如果資料夾裡只有：

```text
檔名.pdf.2
檔名.pdf.3
```

程式會拒絕合併，因為分段必須從 `.1` 開始。

### 4. 中間缺段

如果資料夾裡有：

```text
檔名.pdf.1
檔名.pdf.3
```

程式會提示缺少 `.2`。

### 5. 無法寫入輸出檔

若輸出的 `檔名_merged.pdf` 正被其他程式開啟，可能無法覆蓋。請先關閉該檔案後再試一次。

## 備註

目前這個工具是單檔 Python GUI 程式，沒有另外打包成 `.exe`。如果之後需要，我可以再把它包成可直接雙擊啟動的版本。

## 下載 EXE

這個 repo 已加入 GitHub Actions 自動打包流程。每次推送到 `main`，或手動執行 workflow 後，GitHub 都會產生 Windows `.exe`。

下載方式：

1. 打開 GitHub 專案頁面
2. 進入 `Actions`
3. 點選 `Build Windows EXE`
4. 打開成功的 workflow run
5. 在頁面下方 `Artifacts` 下載 `pdf-split-merger-exe`

解壓縮後會得到：

```text
pdf-split-merger.exe
```
