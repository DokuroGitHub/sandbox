let body = {
  "task": "compile_python",
  "context": "string",
  "params": { "user_id": "dovt2" }
}

body.context = `
import pandas as pd
from datetime import datetime

# Sheet 1: Lịch trình chi tiết
itinerary_data = {
    "Ngày": [
        "2025-07-15", "2025-07-15", "2025-07-15",
        "2025-07-16", "2025-07-16",
        "2025-07-17", "2025-07-17",
        "2025-07-18",
        "2025-07-19"
    ],
    "Địa điểm": [
        "Dinh Cậu", "Bãi Sao", "Chợ đêm Phú Quốc",
        "VinWonders", "Vinpearl Safari",
        "Hòn Thơm", "Cáp treo Hòn Thơm",
        "Sunset Sanato",
        "Mua sắm đặc sản"
    ],
    "Ghi chú": [
        "Tham quan, chụp ảnh", "Tắm biển, nghỉ ngơi", "Ăn uống, mua sắm",
        "Công viên giải trí", "Tham quan safari",
        "Tắm biển", "Trải nghiệm cáp treo vượt biển",
        "Ngắm hoàng hôn, chụp ảnh",
        "Chuẩn bị về lại"
    ]
}

# Sheet 2: Chi phí
cost_data = {
    "Hạng mục": ["Vé máy bay", "Khách sạn", "Thuê xe", "Vé VinWonders", "Vé Safari", "Cáp treo", "Ăn uống", "Khác"],
    "Chi phí (VND)": [3000000, 4000000, 1000000, 1000000, 800000, 600000, 2500000, 500000],
    "Ghi chú": [
        "Khứ hồi HCM - Phú Quốc", "4 đêm tại resort", "Thuê xe máy/ô tô",
        "2 người", "2 người", "2 người", "5 ngày", "Mua sắm, phát sinh"
    ]
}

# Create DataFrames
df_itinerary = pd.DataFrame(itinerary_data)
df_cost = pd.DataFrame(cost_data)

# Save to Excel with 2 sheets
excel_path = "/mnt/data/KeHoach_PhuQuoc.xlsx"
with pd.ExcelWriter(excel_path, engine="openpyxl") as writer:
    df_itinerary.to_excel(writer, sheet_name="LichTrinh", index=False)
    df_cost.to_excel(writer, sheet_name="ChiPhi", index=False)

excel_path

`

console.log(JSON.stringify(body, null, 2));
