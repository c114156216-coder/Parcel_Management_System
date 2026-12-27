
# 智慧社區包裹收發管理系統

## 一、專題介紹

本專題為程式設計（三）期末專題，透過 Python、
PyQt5 與 SQLite 建立智慧社區包裹收發管理系統，
協助社區管理人員進行包裹登記、查詢、領取、
刪除、逾期提醒及統計分析，提升包裹管理效率。

## 二、開發環境

- Windows
- Visual Studio Code
- Python
- PyQt5
- SQLite
- Matplotlib
- Git / GitHub

## 三、系統功能

- 包裹資料登記
- 輸入欄位完整性檢查
- 重複包裹編號檢查
- 包裹資料永久儲存
- 關鍵字搜尋
- 包裹領取及時間紀錄
- 包裹刪除及二次確認
- 包裹狀態篩選
- 逾期未領取提醒
- 逾期包裹紅色標示
- 包裹數量統計
- Matplotlib 統計長條圖
- 表格資料排序
- 圖形化操作介面

## 四、專案架構

    Parcel_Management_System/
    ├── main.py
    ├── ui.py
    ├── parcel_manager.py
    ├── database.py
    ├── requirements.txt
    ├── README.md
    ├── .gitignore
    ├── data/
    │   └── parcels.db
    └── docs/
        ├── ai_prompts.md
        └── test_report.md

data 資料夾及 SQLite 資料庫由程式建立，
不包含於 GitHub 上傳內容。

## 五、程式模組說明

| 檔案 | 功能 |
|---|---|
| main.py | 啟動系統 |
| ui.py | PyQt5 操作介面及圖表展示 |
| parcel_manager.py | 包裹管理商業邏輯及篩選策略 |
| database.py | SQLite 資料庫存取 |
| requirements.txt | Python 套件清單 |
| docs/ai_prompts.md | AI 提示詞紀錄 |
| docs/test_report.md | 系統測試紀錄 |

## 六、設計模式

本系統使用 Strategy（策略設計模式），
將不同包裹狀態的篩選規則獨立處理。

包含以下篩選策略：

- 全部包裹
- 未領取包裹
- 已領取包裹
- 逾期未領取包裹

透過切換不同策略，降低程式耦合程度，
並提升程式的可維護性及擴充性。

## 七、資料庫欄位

| 欄位 | 說明 |
|---|---|
| id | 包裹識別編號 |
| name | 住戶姓名 |
| room | 戶號 |
| company | 物流公司 |
| tracking | 包裹編號 |
| arrival_time | 登記時間 |
| status | 領取狀態 |
| pickup_time | 領取時間 |

## 八、逾期及統計規則

- 系統以 3 天作為逾期判斷基準。
- 已領取包裹不列入逾期未領取統計。
- 逾期未領取屬於未領取包裹的子集合。
- 包裹總數等於已領取與未領取數量之和。
- 相同包裹編號不得透過操作介面重複登記。

## 九、組員分工

### 組員 A

- 專案初始化
- 基礎操作介面
- SQLite 資料庫建立
- 包裹登記、搜尋及領取功能
- 包裹刪除功能
- 重複包裹編號檢查
- GitHub 共同開發管理
- 系統整合及功能驗收

### 組員 B

- 包裹統計功能
- 包裹狀態篩選
- 逾期提醒功能
- Matplotlib 統計圖表
- 操作介面美化
- 商業邏輯模組
- Strategy 策略設計模式

### 共同完成

- 系統測試
- 程式整合
- AI 使用紀錄
- 專題書面報告
- 期末成果展示

## 十、安裝及執行方式

下載專案：

    git clone https://github.com/c114156216-coder/Parcel_Management_System.git

進入專案：

    cd Parcel_Management_System

安裝必要套件：

    py -m pip install -r requirements.txt

啟動系統：

    py main.py

若為私人儲存庫，下載者須具有存取權限。

## 十一、GitHub 共同開發

- main：正式版本
- feature/core-system：核心功能及系統整合
- docs/add-ai-prompts-and-test-report：文件開發

程式透過 Git Commit、Push 及 Pull Request
進行版本管理與成果整合。

## 十二、測試及 AI 使用紀錄

本專題使用 AI 輔助程式開發、除錯、
功能測試及文件整理。

相關紀錄保存於：

- docs/ai_prompts.md
- docs/test_report.md

## 十三、專題成果

本系統整合圖形化操作介面、物件導向設計、
SQLite 資料庫、策略設計模式及統計視覺化，
提供社區包裹收發管理所需的基本功能。
