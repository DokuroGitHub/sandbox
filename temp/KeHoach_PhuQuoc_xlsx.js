let body = {
    "task": "compile_python",
    "context": "string",
    "params": { "user_id": "dokuro" }
}

body.context = `
import pandas as pd
from openpyxl import Workbook
from openpyxl.drawing.image import Image as XLImage
from openpyxl.utils.dataframe import dataframe_to_rows

# Sheet 1: Lịch trình đi chơi
itinerary_data = {
    "Ngày": [f"Ngày {i}" for i in range(1, 6)],
    "Địa điểm": [
        "VinWonders, Safari",
        "Bãi Sao, Nhà tù Phú Quốc",
        "Hòn Thơm, Cáp treo",
        "Dinh Cậu, Chợ đêm",
        "Nghỉ ngơi, Mua đặc sản"
    ],
    "Ghi chú": [
        "Công viên giải trí và vườn thú",
        "Bãi biển đẹp và di tích lịch sử",
        "Đi đảo bằng cáp treo vượt biển",
        "Tham quan và mua sắm buổi tối",
        "Chuẩn bị về, thư giãn"
    ]
}
df_itinerary = pd.DataFrame(itinerary_data)

# Sheet 2: Chi phí
cost_data = {
    "Hạng mục": ["Vé máy bay", "Khách sạn", "Đi lại trên đảo", "Vé tham quan", "Ăn uống", "Khác"],
    "Chi phí (VND)": [3000000, 4000000, 1000000, 1500000, 2500000, 500000]
}
df_cost = pd.DataFrame(cost_data)

# Tạo workbook và thêm sheet
wb = Workbook()
ws1 = wb.active
ws1.title = "Lịch trình"
for row in dataframe_to_rows(df_itinerary, index=False, header=True):
    ws1.append(row)

ws2 = wb.create_sheet(title="Chi phí")
for row in dataframe_to_rows(df_cost, index=False, header=True):
    ws2.append(row)

# Lưu file
file_path = "mnt/data/KeHoach_PhuQuoc.xlsx"
wb.save(file_path)

file_path
`

console.log(JSON.stringify(body, null, 2));
