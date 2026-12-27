from datetime import datetime
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QColor
from PyQt5.QtWidgets import (
    QAbstractItemView,
    QComboBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)
import matplotlib
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

from database import ParcelDatabase
from parcel_manager import ParcelManager, STATUS_PICKED_UP

matplotlib.rcParams["font.sans-serif"] = [
    "Microsoft JhengHei",
    "PMingLiU",
    "Noto Sans CJK TC",
    "Arial Unicode MS",
    "DejaVu Sans",
]
matplotlib.rcParams["axes.unicode_minus"] = False


class ParcelChartCanvas(FigureCanvas):
    """嵌入式 Matplotlib 統計圖表元件。"""

    def __init__(self, parent=None) -> None:
        self.figure = Figure(figsize=(8, 2.4), dpi=100)
        self.axes = self.figure.add_subplot(111)
        super().__init__(self.figure)
        self.setParent(parent)

    def update_chart(self, summary: dict[str, int]) -> None:
        self.axes.clear()
        labels = ["總數", "未領取", "已領取", "逾期未領"]
        values = [
            summary["total"],
            summary["pending"],
            summary["picked_up"],
            summary["overdue"],
        ]
        colors = ["#3B82F6", "#F59E0B", "#10B981", "#EF4444"]
        bars = self.axes.bar(labels, values, color=colors, width=0.55)
        self.axes.set_title("包裹狀態統計")
        self.axes.set_ylabel("件\n數", rotation=0, labelpad=15, va="center")
        self.axes.set_ylim(0, max(values + [1]) + 1)
        for bar, val in zip(bars, values):
            self.axes.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height() + 0.15,
                str(val),
                ha="center",
                va="bottom",
                fontsize=9,
            )
        self.figure.tight_layout()
        self.draw()


class ParcelWindow(QWidget):
    FILTER_MODES = [
        ("全部包裹", "all"),
        ("未領取", "pending"),
        ("已領取", "picked_up"),
        ("逾期未領（>=3天）", "overdue"),
    ]

    def __init__(self) -> None:
        super().__init__()
        self.db = ParcelDatabase()
        self.manager = ParcelManager(self.db, overdue_days=3)
        self.current_filter_mode = "all"
        self.current_sort_col = 0      # 預設依第 0 欄（ID）排序
        self.sort_ascending = True    # 預設id正序（新→舊）

        self.setWindowTitle("智慧社區包裹收發管理系統")
        self.resize(1180, 780)
        self._apply_styles()
        self._build_ui()
        self.load_parcels()

    def _apply_styles(self) -> None:
        self.setStyleSheet("""
            QWidget { font-family: 'Microsoft JhengHei', sans-serif; font-size: 13px; }
            QGroupBox { font-weight: bold; border: 1px solid #CBD5E1; border-radius: 6px; margin-top: 8px; padding-top: 10px; }
            QPushButton { background-color: #2563EB; color: white; border: none; border-radius: 4px; padding: 7px 14px; }
            QPushButton:hover { background-color: #1D4ED8; }
            QPushButton#dangerBtn { background-color: #DC2626; }
            QPushButton#dangerBtn:hover { background-color: #B91C1C; }
            QLabel.statCard { background-color: #F8FAFC; border: 1px solid #CBD5E1; border-radius: 6px; padding: 10px; font-weight: bold; }
        """)

    def _make_stat_card(self, label_text: str) -> QLabel:
        card = QLabel(f"{label_text}\n0")
        card.setAlignment(Qt.AlignCenter)
        card.setProperty("class", "statCard")
        card.setStyleSheet(
            "background-color: #F8FAFC; border: 1px solid #CBD5E1; "
            "border-radius: 6px; padding: 10px; font-weight: bold; font-size: 15px;"
        )
        return card

    def _build_ui(self) -> None:
        title = QLabel("智慧社區包裹收發管理系統")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size: 24px; font-weight: bold; margin: 4px 0;")

        # 統計卡片列
        self.card_total = self._make_stat_card("包裹總數")
        self.card_pending = self._make_stat_card("未領取")
        self.card_picked = self._make_stat_card("已領取")
        self.card_overdue = self._make_stat_card("逾期未領")

        stats_layout = QHBoxLayout()
        for card in (self.card_total, self.card_pending, self.card_picked, self.card_overdue):
            stats_layout.addWidget(card)

        # 新增表單
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("請輸入住戶姓名")
        self.room_input = QLineEdit()
        self.room_input.setPlaceholderText("例如：A101")
        self.company_input = QComboBox()
        self.company_input.addItems([
            "請選擇物流公司", "黑貓宅急便", "新竹物流",
            "中華郵政", "宅配通", "嘉南大里", "其他",
        ])
        self.tracking_input = QLineEdit()
        self.tracking_input.setPlaceholderText("請輸入包裹編號")

        form_layout = QFormLayout()
        form_layout.addRow("住戶姓名：", self.name_input)
        form_layout.addRow("戶號：", self.room_input)
        form_layout.addRow("物流公司：", self.company_input)
        form_layout.addRow("包裹編號：", self.tracking_input)

        self.add_button = QPushButton("新增包裹")
        self.add_button.clicked.connect(self.add_parcel)

        input_group = QGroupBox("包裹登記")
        input_box_layout = QVBoxLayout()
        input_box_layout.addLayout(form_layout)
        input_box_layout.addWidget(self.add_button)
        input_group.setLayout(input_box_layout)

        # 動態搜尋與狀態篩選（lambda 切換策略）
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("請輸入住戶姓名、戶號或包裹編號")
        self.search_input.textChanged.connect(self.load_parcels)
        self.search_button = QPushButton("搜尋")
        self.search_button.clicked.connect(self.load_parcels)
        self.clear_button = QPushButton("清除搜尋")
        self.clear_button.clicked.connect(self.clear_search)

        self.filter_combo = QComboBox()
        for label, _ in self.FILTER_MODES:
            self.filter_combo.addItem(label)
        self.filter_combo.currentIndexChanged.connect(
            lambda idx: self._on_filter_changed(self.FILTER_MODES[idx][1])
        )

        filter_layout = QHBoxLayout()
        filter_layout.addWidget(self.search_input)
        filter_layout.addWidget(self.search_button)
        filter_layout.addWidget(self.clear_button)
        filter_layout.addWidget(QLabel("狀態篩選："))
        filter_layout.addWidget(self.filter_combo)

        # 表格（支援直接點表頭排序，顯示 ▲▼ 箭頭）
        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            "ID", "住戶姓名", "戶號", "物流公司",
            "包裹編號", "登記時間", "領取狀態", "領取時間",
        ])
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.Stretch)
        header.setSortIndicatorShown(True)
        header.setSortIndicator(self.current_sort_col, Qt.AscendingOrder)
        header.sectionClicked.connect(self._on_header_clicked)

        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)

        # 操作列
        self.pickup_button = QPushButton("確認領取")
        self.pickup_button.clicked.connect(self.pickup_parcel)
        self.delete_button = QPushButton("刪除紀錄")
        self.delete_button.setObjectName("dangerBtn")
        self.delete_button.clicked.connect(self.delete_parcel)

        action_layout = QHBoxLayout()
        action_layout.addWidget(self.pickup_button)
        action_layout.addWidget(self.delete_button)

        # 統計圖表
        self.chart_canvas = ParcelChartCanvas(self)
        chart_group = QGroupBox("包裹統計圖表")
        chart_layout = QVBoxLayout()
        chart_layout.addWidget(self.chart_canvas)
        chart_group.setLayout(chart_layout)

        main_layout = QVBoxLayout()
        main_layout.addWidget(title)
        main_layout.addLayout(stats_layout)
        main_layout.addWidget(input_group)
        main_layout.addLayout(filter_layout)
        main_layout.addWidget(self.table)
        main_layout.addLayout(action_layout)
        main_layout.addWidget(chart_group)
        self.setLayout(main_layout)

    def _on_filter_changed(self, mode: str) -> None:
        self.current_filter_mode = mode
        self.load_parcels()

    def _on_header_clicked(self, col_index: int) -> None:
        if self.current_sort_col == col_index:
            self.sort_ascending = not self.sort_ascending
        else:
            self.current_sort_col = col_index
            self.sort_ascending = True

        order = Qt.AscendingOrder if self.sort_ascending else Qt.DescendingOrder
        self.table.horizontalHeader().setSortIndicator(col_index, order)
        self.load_parcels()

    def add_parcel(self) -> None:
        name = self.name_input.text().strip()
        room = self.room_input.text().strip()
        company = self.company_input.currentText()
        tracking = self.tracking_input.text().strip()

        if not name or not room or not tracking:
            QMessageBox.warning(self, "輸入錯誤", "請完整填寫包裹資料！")
            return
        if self.company_input.currentIndex() == 0:
            QMessageBox.warning(self, "輸入錯誤", "請選擇物流公司！")
            return
        if self.manager.is_duplicate_tracking(tracking):
            QMessageBox.warning(self, "重複單號", f"包裹編號 {tracking} 已存在，請勿重複登記！")
            return

        try:
            self.db.insert_parcel(name, room, company, tracking)
        except Exception as exc:
            QMessageBox.critical(self, "儲存失敗", str(exc))
            return

        QMessageBox.information(self, "新增成功", "包裹登記成功！")
        self.name_input.clear()
        self.room_input.clear()
        self.tracking_input.clear()
        self.company_input.setCurrentIndex(0)
        self.load_parcels()

    def load_parcels(self) -> None:
        keyword = self.search_input.text().strip()
        base_rows = (
            self.db.search_parcels(keyword) if keyword else self.db.get_all_parcels()
        )
        now = datetime.now()
        summary = self.manager.summarize(base_rows, now=now)
        filtered_rows = self.manager.filter_parcels(
            base_rows, self.current_filter_mode, now=now
        )

        # 依目前點選的表頭欄位排序（套用在搜尋與篩選後的結果上）
        def sort_key(row):
            if self.current_sort_col == 0:  # ID 依數值排序
                return int(row[0])
            elif self.current_sort_col == 6:  # 領取狀態（逾期 → 未領 → 已領）
                if self.manager.is_overdue(row, now=now):
                    return 0
                order = {"未領取": 1, STATUS_PICKED_UP: 2}
                return order.get(row[6], 9)
            return str(row[self.current_sort_col] or "")

        filtered_rows = sorted(
            filtered_rows, key=sort_key, reverse=not self.sort_ascending
        )

        self.card_total.setText(f"包裹總數\n{summary['total']}")
        self.card_pending.setText(f"未領取\n{summary['pending']}")
        self.card_picked.setText(f"已領取\n{summary['picked_up']}")
        self.card_overdue.setText(f"逾期未領\n{summary['overdue']}")
        self.chart_canvas.update_chart(summary)

        self.table.clearSelection()
        self.table.setCurrentCell(-1, -1)
        self.table.setRowCount(len(filtered_rows))

        overdue_bg = QColor("#FEE2E2")
        overdue_fg = QColor("#991B1B")

        for row_idx, parcel in enumerate(filtered_rows):
            is_overdue = self.manager.is_overdue(parcel, now=now)
            for col_idx, value in enumerate(parcel):
                text = "" if value is None else str(value)
                item = QTableWidgetItem(text)
                item.setTextAlignment(Qt.AlignCenter)
                if is_overdue:
                    item.setBackground(overdue_bg)
                    item.setForeground(overdue_fg)
                self.table.setItem(row_idx, col_idx, item)

    def pickup_parcel(self) -> None:
        row = self.table.currentRow()
        if row == -1:
            QMessageBox.warning(self, "操作錯誤", "請先選擇要領取的包裹！")
            return

        parcel_id = int(self.table.item(row, 0).text())
        status = self.table.item(row, 6).text()
        if status == STATUS_PICKED_UP:
            QMessageBox.warning(self, "操作錯誤", "此包裹已經領取！")
            return

        reply = QMessageBox.question(
            self, "領取確認", "確定要將此包裹標記為已領取嗎？",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No,
        )
        if reply != QMessageBox.Yes:
            return

        try:
            success = self.db.pickup_parcel(parcel_id)
        except Exception as exc:
            QMessageBox.critical(self, "更新失敗", str(exc))
            return

        if success:
            QMessageBox.information(self, "領取成功", "包裹領取完成！")
        else:
            QMessageBox.warning(self, "領取失敗", "包裹狀態無法更新！")
        self.load_parcels()

    def delete_parcel(self) -> None:
        row = self.table.currentRow()
        if row == -1:
            QMessageBox.warning(self, "操作錯誤", "請先選擇要刪除的包裹紀錄！")
            return
        if not hasattr(self.db, "delete_parcel"):
            QMessageBox.information(
                self,
                "待協作確認",
                "database.py 尚未提供 delete_parcel；依共同開發規則第 4 條，需先與組員 A 討論後再新增。",
            )
            return

        parcel_id = int(self.table.item(row, 0).text())
        reply = QMessageBox.question(
            self, "刪除確認", f"確定要刪除 ID {parcel_id} 的包裹紀錄嗎？",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No,
        )
        if reply != QMessageBox.Yes:
            return

        try:
            deleted = self.db.delete_parcel(parcel_id)
        except Exception as exc:
            QMessageBox.critical(self, "刪除失敗", str(exc))
            return

        if deleted:
            QMessageBox.information(self, "刪除成功", "包裹紀錄已刪除！")
        else:
            QMessageBox.warning(self, "刪除失敗", "找不到該筆紀錄！")
        self.load_parcels()

    def clear_search(self) -> None:
        self.search_input.clear()
        self.filter_combo.setCurrentIndex(0)
        self.current_filter_mode = "all"
        self.load_parcels()