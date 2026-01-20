import os
import json

root = "data/keyframe"
output_json = "path_keyframe.json"

result = {}
index = 0

# duyệt từng thư mục con Lxx_Vxxx
for folder in sorted(os.listdir(root)):
    folder_path = os.path.join(root, folder)
    if not os.path.isdir(folder_path):
        continue
    
    # lấy danh sách file .webp
    files = sorted([
        f for f in os.listdir(folder_path)
        if f.endswith(".webp")
    ], key=lambda x: int(x.split("_")[1].split(".")[0]))

    # thêm vào json
    for file in files:
        relative_path = f"../../data/keyframe/{folder}/{file}"
        result[str(index)] = relative_path
        index += 1

# lưu json
with open(output_json, "w", encoding="utf-8") as f:
    json.dump(result, f, indent=2, ensure_ascii=False)

print(f"✔ Tạo file {output_json} thành công!")
print(f"✔ Tổng số keyframe: {index}")
