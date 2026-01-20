import json
import os
import requests
from concurrent.futures import ThreadPoolExecutor, as_completed
from tqdm import tqdm

def check_youtube_link(entry):
    url = entry.get('watch_url')
    folder = entry.get('folder')
    
    if not url:
        return entry, False, "No URL"

    try:
        # Using a HEAD request is faster but sometimes YouTube blocks it or returns 200 even if video is unavailable (e.g. private).
        # A GET request is more reliable but slower.
        # We will try GET request with a timeout.
        response = requests.get(url, timeout=5)
        
        # Check for specific text in response that indicates video is unavailable
        if "Video unavailable" in response.text:
             return entry, False, "Video unavailable"
        
        if response.status_code == 200:
            return entry, True, "OK"
        else:
            return entry, False, f"Status code: {response.status_code}"
            
    except requests.RequestException as e:
        return entry, False, str(e)

def main():
    # Path to the input JSON file
    input_file = os.path.join(os.path.dirname(__file__), 'Youtube_URL_new.json')
    # Fallback to Youtube_URL.json if new one doesn't exist
    if not os.path.exists(input_file):
        input_file = os.path.join(os.path.dirname(__file__), 'Youtube_URL.json')

    output_file = os.path.join(os.path.dirname(__file__), 'Youtube_URL_status.json')
    
    print(f"Reading from: {input_file}")

    try:
        with open(input_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except FileNotFoundError:
        print(f"File not found: {input_file}")
        return

    results = []
    dead_links = []
    
    # Use ThreadPoolExecutor for concurrent checking
    max_workers = 10  # Adjust based on your network and needs
    
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        # Submit all tasks
        future_to_entry = {executor.submit(check_youtube_link, entry): entry for entry in data}
        
        # Process results as they complete
        for future in tqdm(as_completed(future_to_entry), total=len(data), desc="Checking URLs"):
            entry, is_alive, status = future.result()
            
            result_entry = entry.copy()
            result_entry['is_alive'] = is_alive
            result_entry['status'] = status
            
            results.append(result_entry)
            
            if not is_alive:
                dead_links.append(result_entry)

    # Sort results by folder for consistency
    results.sort(key=lambda x: x.get('folder', ''))

    # Save all results
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
        
    # Save dead links to a separate file for easy review
    dead_links_file = os.path.join(os.path.dirname(__file__), 'dead_links.json')
    with open(dead_links_file, 'w', encoding='utf-8') as f:
        json.dump(dead_links, f, indent=2, ensure_ascii=False)

    print(f"\nCheck complete.")
    print(f"Total processed: {len(results)}")
    print(f"Alive: {len(results) - len(dead_links)}")
    print(f"Dead/Unavailable: {len(dead_links)}")
    print(f"Full results saved to: {output_file}")
    print(f"Dead links saved to: {dead_links_file}")

if __name__ == "__main__":
    main()
