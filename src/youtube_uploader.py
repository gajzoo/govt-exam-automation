"""
YouTube video uploader with quota management
"""
import os
import logging
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from google_auth_oauthlib.flow import InstalledAppFlow
from .quota_manager import QuotaManager

logger = logging.getLogger(__name__)

class YouTubeUploader:
    SCOPES = ['https://www.googleapis.com/auth/youtube.upload']
    
    def __init__(self):
        self.quota_manager = QuotaManager()
        self.accounts = os.getenv('YOUTUBE_ACCOUNTS', '').split(',')
    
    def _get_credentials(self, account_file):
        """Get or refresh credentials"""
        token_file = account_file.replace('credentials', 'token')
        creds = None
        
        if os.path.exists(token_file):
            creds = Credentials.from_authorized_user_file(token_file, self.SCOPES)
        
        if not creds or not creds.valid:
            flow = InstalledAppFlow.from_client_secrets_file(
                account_file, self.SCOPES
            )
            creds = flow.run_local_server(port=0)
            
            with open(token_file, 'w') as token:
                token.write(creds.to_json())
        
        return creds
    
    def upload(self, file_path, title, description="Govt Exam Preparation"):
        """Upload video to YouTube"""
        try:
            # Get account with available quota
            account = self.quota_manager.get_available_account(self.accounts)
            if not account:
                logger.error("❌ All accounts quota exhausted!")
                return None
            
            logger.info(f"Using account: {account}")
            
            # Build YouTube service
            creds = self._get_credentials(f"config/{account}")
            youtube = build('youtube', 'v3', credentials=creds)
            
            # Prepare request
            body = {
                'snippet': {
                    'title': title,
                    'description': description,
                    'categoryId': '27'
                },
                'status': {
                    'privacyStatus': 'unlisted'
                }
            }
            
            media = MediaFileUpload(
                file_path,
                chunksize=10*1024*1024,
                resumable=True
            )
            
            request = youtube.videos().insert(
                part='snippet,status',
                body=body,
                media_body=media
            )
            
            # Upload with progress
            response = None
            while response is None:
                status, response = request.next_chunk()
                if status:
                    progress = int(status.progress() * 100)
                    logger.info(f"Upload progress: {progress}%")
            
            video_id = response['id']
            video_url = f"https://www.youtube.com/watch?v={video_id}"
            
            # Update quota
            self.quota_manager.increment_usage(account)
            
            return video_url
            
        except Exception as e:
            logger.error(f"YouTube upload failed: {e}", exc_info=True)
            return None