from PyQt5.QtWidgets import (
    QWidget, QLabel, QVBoxLayout,
    QLineEdit, QComboBox, QPushButton,
    QFormLayout, QMessageBox,
    QTableWidget, QTableWidgetItem,
    QHeaderView, QAbstractItemView,
    QHBoxLayout
)
from PyQt5.QtCore import Qt
from database import ParcelDatabase




class ParcelWindow(QWidget):

    def __init__(self):
        super().__init__()
         
         # 初始化資料庫
        self.db = ParcelDatabase()

        # 設定視窗標題及大小
        self.setWindowTitle("智慧社區包裹收發管理系統")
        self.resize(1100, 650)
        # 建立系統標題
        title = QLabel("智慧社區包裹收發管理系統")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet(
            "font-size: 24px; font-weight: bold;"
        )

        # 建立住戶姓名輸入欄位
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("請輸入住戶姓名")

        # 建立戶號輸入欄位
        self.room_input = QLineEdit()
        self.room_input.setPlaceholderText("例如：A101")

        # 建立物流公司下拉選單
        self.company_input = QComboBox()
        self.company_input.addItems([
            "請選擇物流公司",
            "黑貓宅急便",
            "新竹物流",
            "中華郵政",
            "宅配通",
            "嘉南大里",
            "其他"
])
        

        # 建立包裹編號輸入欄位
        self.tracking_input = QLineEdit()
        self.tracking_input.setPlaceholderText("請輸入包裹編號")

        
        # 建立新增包裹按鈕
        self.add_button = QPushButton("新增包裹")
        self.add_button.clicked.connect(self.add_parcel)

        # 建立確認領取按鈕
        self.pickup_button = QPushButton("確認領取")
        self.pickup_button.clicked.connect(self.pickup_parcel)

        # 刪除包裹按鈕
        self.delete_button = QPushButton("刪除包裹")
        self.delete_button.clicked.connect(self.delete_parcel)

        # 建立表單版面
        form_layout = QFormLayout()
        form_layout.addRow("住戶姓名：", self.name_input)
        form_layout.addRow("戶號：", self.room_input)
        form_layout.addRow("物流公司：", self.company_input)
        form_layout.addRow("包裹編號：", self.tracking_input)

        
        # 建立搜尋欄位
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(
            "請輸入住戶姓名、戶號或包裹編號"
        )

        # 建立搜尋按鈕
        self.search_button = QPushButton("搜尋")
        self.search_button.clicked.connect(
            self.load_parcels
        )

        # 建立清除搜尋按鈕
        self.clear_button = QPushButton("清除搜尋")
        self.clear_button.clicked.connect(
            self.clear_search
        )

        # 建立水平搜尋版面
        search_layout = QHBoxLayout()
        search_layout.addWidget(self.search_input)
        search_layout.addWidget(self.search_button)
        search_layout.addWidget(self.clear_button)

        # 建立包裹資料表格
        self.table = QTableWidget()

        # 設定表格欄位數量
        self.table.setColumnCount(8)

        # 設定表格欄位名稱
        self.table.setHorizontalHeaderLabels([
            "ID",
            "住戶姓名",
            "戶號",
            "物流公司",
            "包裹編號",
            "登記時間",
            "領取狀態",
            "領取時間"
        ])

        # 自動調整欄位寬度
        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.Stretch
        )

        # 禁止直接修改表格資料
        self.table.setEditTriggers(
            QAbstractItemView.NoEditTriggers
        )

        # 點選時選取整列
        self.table.setSelectionBehavior(
            QAbstractItemView.SelectRows
        )

       
        # 建立主要版面
        layout = QVBoxLayout()
        layout.addWidget(title)
        layout.addSpacing(20)
        layout.addLayout(form_layout)
        layout.addWidget(self.add_button)

        # 加入包裹資料列表
        layout.addSpacing(20)
        layout.addWidget(QLabel("包裹資料列表"))
        layout.addLayout(search_layout)
        layout.addWidget(self.table)
        layout.addWidget(self.pickup_button)
        layout.addWidget(self.delete_button)

        # 套用版面
        self.setLayout(layout)

        # 載入資料庫紀錄
        self.load_parcels()


    def add_parcel(self):

        # 取得使用者輸入的資料
        name = self.name_input.text().strip()
        room = self.room_input.text().strip()
        company = self.company_input.currentText()
        tracking = self.tracking_input.text().strip()

        # 檢查文字欄位是否為空白
        if not name or not room or not tracking:
            QMessageBox.warning(
                self, "輸入錯誤", "請完整填寫包裹資料！"
            )
            return

        # 檢查是否選擇物流公司
        if self.company_input.currentIndex() == 0:
            QMessageBox.warning(
                self, "輸入錯誤", "請選擇物流公司！"
            )
            return

        # 將包裹資料寫入資料庫
        
        try:
            # 檢查包裹編號是否重複
            if self.db.tracking_exists(tracking):
                QMessageBox.warning(
                    self,
                    "重複登記",
                    "此包裹編號已存在，請勿重複登記！"
                )
                return

            self.db.insert_parcel(name, room, company, tracking)


        except Exception as e:
            QMessageBox.critical(
                self, "儲存失敗", str(e)
            )
            return

        # 顯示新增成功訊息
        QMessageBox.information(
            self, "新增成功", "包裹登記成功！"
        )

        # 清空輸入欄位
        self.name_input.clear()
        self.room_input.clear()
        self.tracking_input.clear()
        self.company_input.setCurrentIndex(0)
                
        # 重新載入包裹資料列表
        self.load_parcels()

    
    def load_parcels(self):

        # 取得搜尋關鍵字
        keyword = self.search_input.text().strip()

        # 判斷是否有搜尋條件
        if keyword:
            parcels = self.db.search_parcels(keyword)
        else:
            parcels = self.db.get_all_parcels()

        # 清除原本的選取狀態
        self.table.clearSelection()
        self.table.setCurrentCell(-1, -1)

        # 設定表格列數
        self.table.setRowCount(len(parcels))

        # 逐筆讀取包裹資料
        for row, parcel in enumerate(parcels):

            for col, value in enumerate(parcel):

                if value is None:
                    value = ""

                item = QTableWidgetItem(str(value))
                item.setTextAlignment(Qt.AlignCenter)

                self.table.setItem(row, col, item)

        
    def pickup_parcel(self):

        # 取得目前選取的資料列
        row = self.table.currentRow()

        # 檢查是否選取包裹
        if row == -1:
            QMessageBox.warning(
                self, "操作錯誤", "請先選擇要領取的包裹！"
            )
            return

        # 取得包裹 ID 及領取狀態
        parcel_id = int(self.table.item(row, 0).text())
        status = self.table.item(row, 6).text()

        # 檢查是否已經領取
        if status == "已領取":
            QMessageBox.warning(
                self, "操作錯誤", "此包裹已經領取！"
            )
            return

        # 詢問是否確認領取
        reply = QMessageBox.question(
            self,
            "領取確認",
            "確定要將此包裹標記為已領取嗎？",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )

        if reply != QMessageBox.Yes:
            return

        # 更新資料庫
        try:
            success = self.db.pickup_parcel(parcel_id)

        except Exception as e:
            QMessageBox.critical(
                self, "更新失敗", str(e)
            )
            return

        # 顯示執行結果
        if success:
            QMessageBox.information(
                self, "領取成功", "包裹領取完成！"
            )
        else:
            QMessageBox.warning(
                self, "領取失敗", "包裹狀態無法更新！"
            )

        # 重新載入資料列表
        self.load_parcels()


    def clear_search(self):

        # 清空搜尋關鍵字
        self.search_input.clear()

        # 重新顯示所有包裹
        self.load_parcels()


    def delete_parcel(self):

        # 取得目前選取的資料列
        row = self.table.currentRow()

        if row == -1:
            QMessageBox.warning(
                self,
                "操作錯誤",
                "請先選擇要刪除的包裹！"
            )
            return

        # 取得包裹 ID 及包裹編號
        parcel_id = int(self.table.item(row, 0).text())
        tracking = self.table.item(row, 4).text()

        # 二次確認視窗
        reply = QMessageBox.question(
            self,
            "刪除確認",
            f"確定要刪除包裹 {tracking} 嗎？\n刪除後將無法復原！",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )

        if reply != QMessageBox.Yes:
            return

        # 執行資料庫刪除功能
        try:
            success = self.db.delete_parcel(parcel_id)

        except Exception as e:
            QMessageBox.critical(
                self,
                "刪除失敗",
                str(e)
            )
            return

        if success:
            QMessageBox.information(
                self,
                "刪除成功",
                "包裹資料已刪除！"
            )
        else:
            QMessageBox.warning(
                self,
                "刪除失敗",
                "找不到指定的包裹！"
            )

        # 重新整理包裹列表
        self.load_parcels()
