let body = {
  "task": "string",
  "context": "string"
}

body.context = `
from fpdf import FPDF
from datetime import datetime, timedelta

# Define trip details
days = 5
start_date = datetime(2025, 7, 15)
travel_cost = 150  # USD
food_cost_per_day = 30  # USD

locations = [
    ["Bai Sao Beach", "Phu Quoc Night Market", "Ham Ninh Fishing Village"],
    ["Vinpearl Safari", "VinWonders Water Park", "Dinh Cau Temple"],
    ["Hon Thom Island", "Cable Car Ride", "Long Beach"],
    ["Pepper Farm", "Fish Sauce Factory", "Suoi Tranh Waterfall"],
    ["Relaxing at Resort", "Massage & Spa", "Shopping"]
]

# Calculate total food cost
total_food_cost = food_cost_per_day * days
total_cost = travel_cost + total_food_cost

# Create PDF
pdf = FPDF()
pdf.set_auto_page_break(auto=True, margin=15)
pdf.add_page()

# Add title
pdf.set_font("Arial", 'B', 16)
pdf.cell(0, 10, "Phu Quoc 5-Day Travel Plan", ln=True, align="C")

# Add itinerary
pdf.set_font("Arial", '', 12)
pdf.ln(10)
pdf.cell(0, 10, "Itinerary:", ln=True)
for i in range(days):
    day = start_date + timedelta(days=i)
    pdf.cell(0, 10, f"Day {i+1} ({day.strftime('%Y-%m-%d')}): " + ", ".join(locations[i]), ln=True)

# Add second page for costs
pdf.add_page()
pdf.set_font("Arial", 'B', 14)
pdf.cell(0, 10, "Estimated Costs", ln=True)

pdf.set_font("Arial", '', 12)
pdf.ln(5)
pdf.cell(0, 10, f"Travel cost: \${travel_cost}", ln=True)
pdf.cell(0, 10, f"Food cost per day: \${food_cost_per_day}", ln=True)
pdf.cell(0, 10, f"Total food cost ({days} days): \${total_food_cost}", ln=True)
pdf.cell(0, 10, f"Total estimated cost: \${total_cost}", ln=True)

# Save PDF
output_path = "mnt/data/phuquoc_travel_plan.pdf"
pdf.output(output_path)

output_path
`

console.log(JSON.stringify(body, null, 2));
