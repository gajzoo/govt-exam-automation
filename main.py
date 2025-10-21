#!/usr/bin/env python3
"""
Main application entry point
"""
import os
import sys
import logging
from dotenv import load_dotenv
from src.telegram_handler import TelegramBot

# Load environment variables
load_dotenv()

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/bot.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)

def main():
    """Main function"""
    try:
        # Create necessary directories
        os.makedirs('downloads', exist_ok=True)
        os.makedirs('data', exist_ok=True)
        os.makedirs('logs', exist_ok=True)
        os.makedirs('config', exist_ok=True)
        
        logger.info("🚀 Starting Govt Exam Automation Bot...")
        
        # Initialize and run bot
        bot = TelegramBot()
        bot.run()
        
    except KeyboardInterrupt:
        logger.info("⏹️  Bot stopped by user")
    except Exception as e:
        logger.error(f"❌ Fatal error: {e}", exc_info=True)
        sys.exit(1)

if __name__ == "__main__":
    main()