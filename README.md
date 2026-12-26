
# 智慧社區包裹收發管理系統

## 一、專題介紹

本專題為程式設計（三）期末專題，使用 Python、
PyQt5 及 SQLite 建立智慧社區包裹收發管理系統。

透過圖形化操作介面，協助社區管理人員進行包裹登記、
查詢、領取、統計及逾期未領取提醒，提升包裹管理效率。

## 二、開發環境

- 作業系統：Windows
- 開發工具：Visual Studio Code
- 程式語言：Python
- 圖形化介面：PyQt5、matplotlib
- 資料庫：SQLite
- 版本控制：Git、GitHub

## 三、系統功能

### 已完成功能

- [x] 包裹登記
- [x] 輸入資料檢查
- [x] SQLite 資料儲存
- [x] 自動記錄登記時間
- [x] 包裹資料列表
- [x] 包裹領取
- [x] 自動記錄領取時間
- [x] 防止重複領取
- [x] 住戶姓名搜尋
- [x] 戶號搜尋
- [x] 包裹編號搜尋
- [x] 清除搜尋
- [x] 包裹刪除
- [x] 包裹數量統計
- [x] 介面美化
- [x] 重複包裹編號檢查
- [x] 統計圖表
- [x] 逾期未領取提醒
- [x] 領取狀態篩選
- [x] 商業邏輯模組
- [x] 設計模式
- [x] 系統整合測試

## 四、組員工作分配

### 組員 A：核心功能及系統整合

- 主程式開發
- 基礎操作介面
- SQLite 資料庫
- 包裹登記、搜尋及領取
- 包裹刪除
- 重複包裹編號檢查
- 商業邏輯模組
- 設計模式
- GitHub 專案管理
- 最終系統整合

開發分支：feature/core-system

### 組員 B：智慧管理及介面優化

- 包裹總數統計
- 已領取包裹統計
- 未領取包裹統計
- 領取狀態篩選
- 逾期未領取提醒
- 包裹統計圖表
- 系統介面美化
- 負責功能的測試及文件

開發分支：feature/dashboard

### 共同工作

- 系統整合測試
- GitHub 共同開發
- AI Prompt 紀錄
- 期末書面報告
- 期末口頭報告

## 五、專案檔案

| 檔案 | 用途 | 狀態 |
| --- | --- | --- |
| main.py | 系統主程式 | 已建立 |
| ui.py | PyQt5 操作介面 | 已建立 |
| database.py | SQLite 資料庫操作 | 已建立 |
| parcel_manager.py | 商業邏輯模組 | 已建立 |
| requirements.txt | Python 套件清單 | 已建立 |
| .gitignore | Git 排除規則 | 已建立 |
| README.md | 專案共同開發說明 | 已建立 |
| docs/ai_prompts.md | AI 提示詞紀錄 | 規劃中 |
| docs/test_report.md | 功能測試紀錄 | 規劃中 |

## 六、資料庫欄位

資料表名稱：parcels

| 欄位 | 說明 |
| --- | --- |
| id | 系統流水編號 |
| name | 住戶姓名 |
| room | 戶號 |
| company | 物流公司 |
| tracking | 包裹編號 |
| arrival_time | 登記時間 |
| status | 領取狀態 |
| pickup_time | 領取時間 |

領取狀態統一使用：

- 未領取
- 已領取

日期時間格式：

YYYY-MM-DD HH:MM:SS

## 七、系統安裝及執行

下載專案：

    git clone https://github.com/c114156216-coder/Parcel_Management_System.git

進入專案資料夾：

    cd Parcel_Management_System

安裝所需套件：

    py -m pip install -r requirements.txt

執行主程式：

    py main.py

首次執行時，系統會自動建立 SQLite 資料庫。

## 八、共同開發規則

1. 不直接在 main 分支開發新功能。
2. 各組員使用自己的開發分支。
3. 不擅自修改共同資料庫欄位。
4. 修改其他組員負責的程式前，必須先討論。
5. 每完成一項功能，必須進行測試。
6. 完成測試後進行 Git Commit。
7. 透過 Pull Request 合併程式。
8. 不上傳本機資料庫及真實住戶個人資料。
9. 保留實際 AI Prompt 及功能測試紀錄。
10. 不虛構開發成果及測試結果。

## 九、GitHub 儲存庫

https://github.com/c114156216-coder/Parcel_Management_System

## 十、專題開發狀態

目前已完成所有核心功能、智慧管理儀表板（統計卡片、圖表、狀態篩選、動態搜尋、表頭排序）及系統整合測試。
正在進行期末書面報告、功能測試紀錄與 AI 提示詞附錄之最終整理。
