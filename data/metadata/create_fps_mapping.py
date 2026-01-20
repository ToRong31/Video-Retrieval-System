import json

metadata_path = "data/metadata/metadata.json"
output_path = "data/metadata/fps_mapping.json"

# đọc metadata
with open(metadata_path, "r", encoding="utf-8") as f:
    metadata = json.load(f)

fps_mapping = {}

# duyệt từng entry
for item in metadata:
    folder = item["folder"]      # VD: L01_V001
    fps = item["fps"]            # VD: 25.0
    fps_mapping[folder] = fps    # ghi giống format fps_mapping.json

# lưu file JSON mới
with open(output_path, "w", encoding="utf-8") as f:
    json.dump(fps_mapping, f, indent=2)

print("✔ Done! Saved to", output_path)
