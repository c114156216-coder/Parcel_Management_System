
import sqlite3
from pathlib import Path
from datetime import datetime


class ParcelDatabase:

    def __init__(self):

        # 取得專案根目錄
        self.base_dir = Path(__file__).resolve().parent

        # 建立資料存放資料夾
        self.data_dir = self.base_dir / "data"
        self.data_dir.mkdir(exist_ok=True)

        # 設定資料庫路徑
        self.db_path = self.data_dir / "parcels.db"

        # 建立資料表
        self.create_table()

    def create_table(self):

        # 連接 SQLite 資料庫
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # 建立包裹資料表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS parcels (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                room TEXT NOT NULL,
                company TEXT NOT NULL,
                tracking TEXT NOT NULL,
                arrival_time TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT '未領取',
                pickup_time TEXT
            )
        """)

        # 儲存並關閉資料庫
        conn.commit()
        conn.close()
        
    def insert_parcel(self, name, room, company, tracking):

        # 取得目前日期及時間
        arrival_time = datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )

        # 連接資料庫
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # 新增包裹資料
        cursor.execute("""
            INSERT INTO parcels (
                name, room, company, tracking,
                arrival_time, status
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            name, room, company, tracking,
            arrival_time, "未領取"
        ))

        # 儲存並關閉資料庫
        conn.commit()
        conn.close()

    def get_all_parcels(self):

        # 連接資料庫
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # 查詢所有包裹資料
        cursor.execute("""
            SELECT * FROM parcels
            ORDER BY id DESC
        """)

        # 取得所有查詢結果
        parcels = cursor.fetchall()

        # 關閉資料庫
        conn.close()

        # 回傳包裹資料
        return parcels


    def pickup_parcel(self, parcel_id):

        # 取得目前領取時間
        pickup_time = datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )

        # 連接資料庫
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # 更新包裹領取狀態及時間
        cursor.execute("""
            UPDATE parcels
            SET status = ?, pickup_time = ?
            WHERE id = ? AND status = ?
        """, (
            "已領取",
            pickup_time,
            parcel_id,
            "未領取"
        ))

        # 確認是否成功更新資料
        success = cursor.rowcount > 0

        # 儲存並關閉資料庫
        conn.commit()
        conn.close()

        return success


    def search_parcels(self, keyword):

        # 連接資料庫
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # 設定模糊搜尋關鍵字
        keyword = f"%{keyword}%"

        # 搜尋符合條件的包裹
        cursor.execute("""
            SELECT * FROM parcels
            WHERE name LIKE ?
            OR room LIKE ?
            OR tracking LIKE ?
            ORDER BY id DESC
        """, (keyword, keyword, keyword))

        # 取得搜尋結果
        parcels = cursor.fetchall()

        # 關閉資料庫
        conn.close()

        # 回傳搜尋結果
        return parcels


    def delete_parcel(self, parcel_id):

        # 連接資料庫
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # 刪除指定包裹
        cursor.execute("""
            DELETE FROM parcels
            WHERE id = ?
        """, (parcel_id,))

        # 確認是否成功刪除
        success = cursor.rowcount > 0

        # 儲存並關閉資料庫
        conn.commit()
        conn.close()

        return success

    
    def tracking_exists(self, tracking):

        # 連接資料庫
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # 查詢是否存在相同包裹編號
        cursor.execute("""
            SELECT COUNT(*)
            FROM parcels
            WHERE tracking = ?
        """, (tracking,))

        count = cursor.fetchone()[0]

        conn.close()

        # 回傳是否存在
        return count > 0

# 獨立測試資料庫模組
if __name__ == "__main__":
    db = ParcelDatabase()
    print("資料庫建立成功！")
    print(f"資料庫位置：{db.db_path}")
