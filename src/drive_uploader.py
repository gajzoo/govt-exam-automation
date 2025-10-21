"""
Google Drive uploader for PDFs
"""
import os
import logging
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

logger = logging.getLogger(__name__)

class DriveUploader:
    def __init__(self):
        self.creds_file = f"config/{os.getenv('YOUTUBE_ACCOUNTS', '').split(',')[0]}"
    
    def _get_credentials(self):
        """Reuse YouTube credentials for Drive"""
        token_file = self.creds_file.replace('credentials', 'token')
        return Credentials.from_authorized_user_file(
            token_file,
            ['https://www.googleapis.com/auth/drive.file']
        )
    
    def upload(self, file_path, title):
        """Upload file to Google Drive"""
        try:
            creds = self._get_credentials()
            drive = build('drive', 'v3', credentials=creds)
            
            file_metadata = {'name': title}
            media = MediaFileUpload(file_path, mimetype='application/pdf')
            
            file = drive.files().create(
                body=file_metadata,
                media_body=media,
                fields='id, webViewLink'
            ).execute()
            
            # Make public
            drive.permissions().create(
                fileId=file['id'],
                body={'type': 'anyone', 'role': 'reader'}
            ).execute()
            
            return file['webViewLink']
            
        except Exception as e:
            logger.error(f"Drive upload failed: {e}", exc_info=True)
            return None