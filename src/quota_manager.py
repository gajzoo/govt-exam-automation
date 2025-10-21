"""
Manage YouTube quota across multiple accounts
"""
import json
import os
from datetime import datetime

class QuotaManager:
    def __init__(self, data_file='data/quota_tracker.json'):
        self.data_file = data_file
        self.daily_limit = 6
        self.data = self._load_data()
    
    def _load_data(self):
        """Load quota data"""
        if os.path.exists(self.data_file):
            with open(self.data_file, 'r') as f:
                return json.load(f)
        return {}
    
    def _save_data(self):
        """Save quota data"""
        with open(self.data_file, 'w') as f:
            json.dump(self.data, f, indent=2)
    
    def get_available_account(self, accounts):
        """Get account with available quota"""
        today = datetime.now().date().isoformat()
        
        # Reset if new day
        if self.data.get('date') != today:
            self.data = {'date': today, 'usage': {}}
        
        # Find available account
        for account in accounts:
            usage = self.data['usage'].get(account, 0)
            if usage < self.daily_limit:
                return account
        
        return None
    
    def increment_usage(self, account):
        """Increment usage counter"""
        today = datetime.now().date().isoformat()
        
        if self.data.get('date') != today:
            self.data = {'date': today, 'usage': {}}
        
        self.data['usage'][account] = self.data['usage'].get(account, 0) + 1
        self._save_data()