"""
Database operations for storing links
"""
import json
import os
from datetime import datetime

class Database:
    def __init__(self, data_file='data/uploaded_links.json'):
        self.data_file = data_file
    
    def save_link(self, title, link, file_type):
        """Save uploaded link"""
        data = self._load_data()
        
        data.append({
            'id': len(data) + 1,
            'title': title,
            'link': link,
            'type': file_type,
            'uploaded_at': datetime.now().isoformat()
        })
        
        self._save_data(data)
    
    def _load_data(self):
        """Load existing data"""
        if os.path.exists(self.data_file):
            with open(self.data_file, 'r') as f:
                return json.load(f)
        return []
    
    def _save_data(self, data):
        """Save data to file"""
        with open(self.data_file, 'w') as f:
            json.dump(data, f, indent=2)
    
    def get_all_links(self):
        """Get all uploaded links"""
        return self._load_data()