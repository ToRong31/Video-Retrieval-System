import os
import json

media_info_dir = os.path.join(os.path.dirname(__file__), 'media-info')
keyframe_dir = os.path.join(os.path.dirname(__file__), '..', 'keyframe')
output_file = os.path.join(os.path.dirname(__file__), 'Youtube_URL_new.json')

result = []

if not os.path.exists(media_info_dir):
    print(f"Directory not found: {media_info_dir}")
    exit(1)

if not os.path.exists(keyframe_dir):
    print(f"Directory not found: {keyframe_dir}")
    exit(1)

valid_folders = set(os.listdir(keyframe_dir))

files = [f for f in os.listdir(media_info_dir) if f.endswith('.json')]
files.sort()

print(f"Found {len(files)} json files.")

for filename in files:
    file_path = os.path.join(media_info_dir, filename)
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            
        watch_url = data.get('watch_url')
        folder_name = os.path.splitext(filename)[0]
        
        if folder_name not in valid_folders:
            continue

        if watch_url:
            result.append({
                "folder": folder_name,
                "watch_url": watch_url
            })
        else:
            print(f"Warning: 'watch_url' not found in {filename}")
            
    except Exception as e:
        print(f"Error reading {filename}: {e}")

# Sort by folder name to ensure deterministic output
result.sort(key=lambda x: x['folder'])

with open(output_file, 'w', encoding='utf-8') as f:
    json.dump(result, f, indent=2, ensure_ascii=False)

print(f"Successfully processed {len(result)} files. Output saved to {output_file}")
