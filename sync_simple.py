from pymongo import MongoClient
import json
import os

def sync_json_to_mongodb():
    client = MongoClient('mongodb://localhost:27017/')
    db = client['medical_store']
    
    data_files = ['users', 'suppliers', 'medicines', 'sales']
    
    for file_name in data_files:
        json_file = f'data/{file_name}.json'
        if os.path.exists(json_file):
            with open(json_file, 'r') as f:
                data = json.load(f)
            
            db[file_name].delete_many({})
            
            if data:
                for item in data:
                    if 'id' in item:
                        item['_id'] = item['id']
                        del item['id']
                
                db[file_name].insert_many(data)
                print(f"Synced {len(data)} records to {file_name}")
    
    print(f"MongoDB medicines count: {db.medicines.count_documents({})}")

if __name__ == "__main__":
    sync_json_to_mongodb()