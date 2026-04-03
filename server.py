import http.server
import socketserver
import json
import csv
import os
import re
from urllib.parse import parse_qs, urlparse

PORT = int(os.environ.get('PORT', '8000'))
DATA_FILE = 'persistence.json'
CSV_FILES = {
    'dataset1': 'dataset_crawler-google-places_2026-02-09_11-25-38-929.csv',
    'dataset2': 'scrapper_2.csv',
    'dataset3': 'scrapper_3.csv'
}

class RequestHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        parsed_path = urlparse(self.path)
        
        if parsed_path.path == '/api/data':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Cache-Control', 'no-store, no-cache, must-revalidate')
            self.send_header('Pragma', 'no-cache')
            self.end_headers()
            
            data = self.load_data()
            self.wfile.write(json.dumps(data).encode('utf-8'))
            return
            
        return super().do_GET()

    def do_POST(self):
        parsed_path = urlparse(self.path)
        
        if parsed_path.path == '/api/save':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            try:
                payload = json.loads(post_data.decode('utf-8'))
                print(f"Received save request: {payload}")
                self.save_status(payload)
                
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({'status': 'success'}).encode('utf-8'))
            except Exception as e:
                self.send_response(500)
                self.end_headers()
                self.wfile.write(json.dumps({'error': str(e)}).encode('utf-8'))
            return
            
        return super().do_POST()

    def load_data(self):
        # 1. Load Persistence
        saved_state = {}
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, 'r', encoding='utf-8') as f:
                    saved_state = json.load(f)
            except:
                pass

        # 2. Load CSVs
        datasets = {}
        for key, filepath in CSV_FILES.items():
            items = []
            if os.path.exists(filepath):
                # Check encoding/bom
                try:
                    with open(filepath, 'r', encoding='utf-8-sig') as f:
                        reader = csv.DictReader(f)
                        # Normalize headers
                        reader.fieldnames = [name.strip().strip('"') for name in reader.fieldnames]
                        
                        for row in reader:
                            # Generate ID
                            phone = row.get('phone', '').strip()
                            title = row.get('title', '').strip()
                            # ID is phone if exists, else title
                            item_id = re.sub(r'\D', '', phone) if phone else re.sub(r'\W', '', title)
                            
                            # Clean phone for display/logic
                            clean_phone = self.clean_phone(phone)
                            is_mobile = clean_phone.startswith('6') or clean_phone.startswith('7')
                            
                            # Merge with saved state
                            status = saved_state.get(item_id, {}).get('status', 'pending')
                            
                            items.append({
                                'id': item_id,
                                'title': title,
                                'phone': phone,
                                'website': row.get('website', '').strip(),
                                'address': row.get('street', ''),
                                'clean_phone': clean_phone,
                                'is_mobile': is_mobile,
                                'status': status
                            })
                except Exception as e:
                    print(f"Error reading {filepath}: {e}")
            datasets[key] = items
            
        return datasets

    def save_status(self, payload):
        # Payload: { "id": "12345", "status": "contacted" }
        current_state = {}
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, 'r', encoding='utf-8') as f:
                    current_state = json.load(f)
            except:
                pass
        
        item_id = payload.get('id')
        if item_id:
            print(f"Saving status for {item_id}: {payload.get('status')}")
            if item_id not in current_state:
                current_state[item_id] = {}
            current_state[item_id]['status'] = payload.get('status')
            
            with open(DATA_FILE, 'w', encoding='utf-8') as f:
                json.dump(current_state, f, indent=2)
            print(f"Saved to {DATA_FILE}")

    def clean_phone(self, phone_str):
        if not phone_str: return ""
        digits = re.sub(r'\D', '', phone_str)
        if digits.startswith('34') and len(digits) > 9:
            digits = digits[2:]
        return digits

# Run Server
if __name__ == '__main__':
    # Ensure we are in the right directory
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    with socketserver.TCPServer(("", PORT), RequestHandler) as httpd:
        print(f"Serving at http://localhost:{PORT}")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nShutting down server...")
            httpd.server_close()
