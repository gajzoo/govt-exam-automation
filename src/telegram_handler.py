"""
Telegram bot handler for monitoring channel
"""
import os
import logging
from telethon import TelegramClient, events
from dotenv import load_dotenv
from .youtube_uploader import YouTubeUploader
from .drive_uploader import DriveUploader
from .database import Database

load_dotenv()

logger = logging.getLogger(__name__)

class TelegramBot:
    def __init__(self):
        self.api_id = os.getenv('TELEGRAM_API_ID')
        self.api_hash = os.getenv('TELEGRAM_API_HASH')
        self.bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
        self.channel = os.getenv('TELEGRAM_CHANNEL')
        
        self.client = TelegramClient(
            'bot_session',
            self.api_id,
            self.api_hash
        ).start(bot_token=self.bot_token)
        
        self.youtube = YouTubeUploader()
        self.drive = DriveUploader()
        self.db = Database()
        
        self._setup_handlers()
    
    def _setup_handlers(self):
        """Setup event handlers"""
        @self.client.on(events.NewMessage(chats=self.channel))
        async def handle_new_message(event):
            await self._process_message(event)
    
    async def _process_message(self, event):
        """Process incoming messages"""
        try:
            if event.video:
                await self._handle_video(event)
            elif event.document and event.file.mime_type == 'application/pdf':
                await self._handle_pdf(event)
        except Exception as e:
            logger.error(f"Error processing message: {e}", exc_info=True)
    
    async def _handle_video(self, event):
        """Handle video uploads"""
        logger.info(f"📹 New video: {event.file.name}")
        logger.info(f"Size: {event.file.size / (1024*1024):.2f} MB")
        
        # Download
        file_path = await event.download_media(file='downloads/')
        title = event.message.text or event.file.name or "Untitled Video"
        
        # Upload to YouTube
        youtube_link = self.youtube.upload(file_path, title)
        
        if youtube_link:
            self.db.save_link(title, youtube_link, 'video')
            logger.info(f"✅ Saved: {youtube_link}")
        
        # Cleanup
        if os.path.exists(file_path):
            os.remove(file_path)
    
    async def _handle_pdf(self, event):
        """Handle PDF uploads"""
        logger.info(f"📄 New PDF: {event.file.name}")
        
        # Download
        file_path = await event.download_media(file='downloads/')
        title = event.message.text or event.file.name or "Untitled PDF"
        
        # Upload to Drive
        drive_link = self.drive.upload(file_path, title)
        
        if drive_link:
            self.db.save_link(title, drive_link, 'pdf')
            logger.info(f"✅ Saved: {drive_link}")
        
        # Cleanup
        if os.path.exists(file_path):
            os.remove(file_path)
    
    def run(self):
        """Start the bot"""
        logger.info(f"🤖 Bot running... Monitoring {self.channel}")
        self.client.run_until_disconnected()