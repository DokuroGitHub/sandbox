import os
import json
import requests
import pandas as pd

# Load the uploaded JSON file
file_path = "sandbox_temp/dokuro/mnt/data/fai_directline_community.conversationInfo (6).json"
if not os.path.exists(file_path):
    url = "https://s3-hfx03.fptcloud.com/ai-enterprise-chat-bot-ci/2025-07-18/0e5bd8bd-5c30-49c3-b250-8ffc42b9e9f3-fai_directline_community.conversationInfo%20%286%29.json?X-Amz-Expires=36000&X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=ZQ0Q3K7Y6DX55TLMN9YM%2F20250718%2Fsgn%2Fs3%2Faws4_request&X-Amz-Date=20250718T070100Z&X-Amz-SignedHeaders=host&X-Amz-Signature=78580a79ba0e4b911eaef5bb6d8714d398684a490b3ec17659bb38e33ad943b9";
    r = requests.get(url)
    with open(file_path, "wb") as f:
        f.write(r.content)
with open(file_path, "r", encoding="utf-8") as f:
    data = json.load(f)

# Flatten the structure for export
rows = []
for item in data:
    base_info = {
        "UserId": item.get("UserId"),
        "Model": item.get("Model"),
        "Summary": item.get("Summary"),
        "DefaultMessage": item.get("DefaultMessage"),
        "Timestamp": item.get("Timestamp", {}).get("$date"),
        "UpdatedAt": item.get("UpdatedAt", {}).get("$date"),
    }
    conversation_data = item.get("Document", {}).get("ConversationData", [])
    for msg_json in conversation_data:
        try:
            msg = json.loads(msg_json)
            row = base_info.copy()
            row.update({
                "From": msg.get("from", {}).get("name"),
                "Text": msg.get("text"),
                "Time": msg.get("timestamp"),
                "Type": msg.get("type")
            })
            rows.append(row)
        except json.JSONDecodeError:
            continue

# Convert to DataFrame
df = pd.DataFrame(rows)

# Save to Excel
xlsx_path = "sandbox_temp/dokuro/mnt/data/conversation_export.xlsx"
df.to_excel(xlsx_path, index=False)

xlsx_path