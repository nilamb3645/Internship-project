from pymongo import MongoClient
import json
import os

def sync_json_to_mongodb():
    # Connect to MongoDB
    client = MongoClient('mongodb://localhost:27017/')
    db = client['medical_store']
    
    # Load JSON data
    data_files = ['users', 'suppliers', 'medicines', 'sales']
    
    for file_name in data_files:
        json_file = f'data/{file_name}.json'
        if os.path.exists(json_file):
            with open(json_file, 'r') as f:
                data = json.load(f)
            
            # Clear existing collection
            db[file_name].delete_many({})
            
            # Insert new data
            if data:
                # Convert id to _id for MongoDB
                for item in data:
                    if 'id' in item:
                        item['_id'] = item['id']
                        del item['id']
                
                db[file_name].insert_many(data)
                print(f"✓ Synced {len(data)} records to {file_name} collection")
            else:
                print(f"⚠ No data found in {json_file}")
        else:
            print(f"⚠ File not found: {json_file}")
    
    print(f"\n🎉 Sync completed!")
    print(f"MongoDB medicines count: {db.medicines.count_documents({})}")

if __name__ == "__main__":
    sync_json_to_mongodb()