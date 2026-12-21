
import sys
from PyQt5.QtWidgets import QApplication
from ui import ParcelWindow


def main():
    # 建立應用程式
    app = QApplication(sys.argv)

    # 呼叫 ui.py 的視窗類別
    window = ParcelWindow()

    # 顯示視窗
    window.show()

    # 持續執行應用程式
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
