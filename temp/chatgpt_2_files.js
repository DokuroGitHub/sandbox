let body = {
  "task": "compile_python",
  "context": "string",
  "params": { "user_id": "dovt2" }
}

body.context = `
import pandas as pd
from datetime import datetime, timedelta

# Thông tin chung
start_date_1 = datetime(2025, 8, 10)
start_date_2 = datetime(2025, 9, 5)
days = 5

# Dữ liệu kế hoạch 1
itinerary_1 = [
    ["Dinh Cậu", "Bãi Sao", "Chợ đêm Phú Quốc"],
    ["VinWonders", "Vinpearl Safari"],
    ["Hòn Thơm", "Cáp treo Hòn Thơm"],
    ["Lặn ngắm san hô", "Bãi Khem"],
    ["Thư giãn tại resort", "Mua sắm đặc sản"]
]
travel_costs_1 = [1500000, 0, 800000, 500000, 0]
food_costs_1 = [400000, 500000, 450000, 400000, 300000]

# Dữ liệu kế hoạch 2
itinerary_2 = [
    ["Suối Tranh", "Bãi Dài"],
    ["VinWonders", "Chợ Dương Đông"],
    ["Hòn Móng Tay", "Lặn ngắm san hô"],
    ["Grand World", "Vườn tiêu Phú Quốc"],
    ["Cafe ngắm biển", "Thư giãn spa"]
]
travel_costs_2 = [1200000, 200000, 900000, 600000, 0]
food_costs_2 = [350000, 450000, 400000, 380000, 320000]

def create_excel_file(filename, itinerary, travel_costs, food_costs, start_date):
    itinerary_data = []
    for i in range(days):
        date = start_date + timedelta(days=i)
        places = ", ".join(itinerary[i])
        itinerary_data.append([date.strftime("%Y-%m-%d"), f"Ngày {i+1}", places, travel_costs[i], food_costs[i]])

    df = pd.DataFrame(itinerary_data, columns=["Ngày", "Thứ tự", "Địa điểm tham quan", "Chi phí đi lại (VND)", "Chi phí ăn uống (VND)"])
    
    # Tạo file Excel
    file_path = f"/mnt/data/{filename}"
    df.to_excel(file_path, index=False)
    return file_path

file1 = create_excel_file("KeHoach_PhuQuoc_1.xlsx", itinerary_1, travel_costs_1, food_costs_1, start_date_1)
file2 = create_excel_file("KeHoach_PhuQuoc_2.xlsx", itinerary_2, travel_costs_2, food_costs_2, start_date_2)

file1, file2

`

console.log(JSON.stringify(body, null, 2));
