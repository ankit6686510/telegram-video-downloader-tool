#!/usr/bin/env python3
"""
Telegram Channel Video Downloader
Downloads all videos from a public Telegram channel with concurrent downloads for faster speed.
"""

import os
import asyncio
import sys
from pathlib import Path
from telethon import TelegramClient
from telethon.tl.types import MessageMediaDocument, MessageMediaPhoto
from datetime import datetime
import argparse

class TelegramVideoDownloader:
    def __init__(self, api_id, api_hash, session_name='downloader'):
        """
        Initialize the Telegram client.
        
        Args:
            api_id: Your Telegram API ID
            api_hash: Your Telegram API Hash
            session_name: Name for the session file
        """
        self.client = TelegramClient(session_name, api_id, api_hash)
        self.download_path = Path('./downloads')
        self.download_path.mkdir(exist_ok=True)
        
    async def connect(self):
        """Connect to Telegram and handle authentication."""
        await self.client.start()
        print("✓ Connected to Telegram successfully!")
        
    async def get_channel_info(self, channel_url):
        """Get channel information and validate access."""
        try:
            entity = await self.client.get_entity(channel_url)
            print(f"\n📺 Channel: {entity.title}")
            print(f"   Username: @{entity.username if hasattr(entity, 'username') else 'N/A'}")
            return entity
        except Exception as e:
            print(f"❌ Error accessing channel: {e}")
            return None
    
    async def download_video(self, message, channel_name, semaphore):
        """
        Download a single video with semaphore for controlled concurrency.
        
        Args:
            message: Telegram message object
            channel_name: Name of the channel (for folder organization)
            semaphore: Asyncio semaphore for controlling concurrent downloads
        """
        async with semaphore:
            try:
                # Create channel-specific folder
                channel_folder = self.download_path / self.sanitize_filename(channel_name)
                channel_folder.mkdir(exist_ok=True)
                
                # Get video file info
                video = message.media.document
                file_size_mb = video.size / (1024 * 1024)
                
                # Generate filename
                date_str = message.date.strftime('%Y%m%d_%H%M%S')
                
                # Try to get original filename
                filename = None
                for attr in video.attributes:
                    if hasattr(attr, 'file_name') and attr.file_name:
                        filename = attr.file_name
                        break
                
                if not filename:
                    # Generate filename based on date and message ID
                    extension = self.get_video_extension(video.mime_type)
                    filename = f"video_{date_str}_msg{message.id}{extension}"
                
                file_path = channel_folder / self.sanitize_filename(filename)
                
                # Skip if already downloaded
                if file_path.exists():
                    print(f"⏭️  Skipping (already exists): {filename}")
                    return True
                
                print(f"⬇️  Downloading: {filename} ({file_size_mb:.2f} MB)")
                
                # Download with progress callback
                await self.client.download_media(
                    message.media,
                    file=str(file_path),
                    progress_callback=lambda current, total: self.progress_callback(
                        current, total, filename
                    )
                )
                
                print(f"✅ Downloaded: {filename}")
                return True
                
            except Exception as e:
                print(f"❌ Error downloading video: {e}")
                return False
    
    def progress_callback(self, current, total, filename):
        """Display download progress."""
        percent = (current / total) * 100
        # Only print every 10% to reduce output spam
        if int(percent) % 10 == 0:
            print(f"   Progress for {filename}: {percent:.1f}%", end='\r')
    
    @staticmethod
    def sanitize_filename(filename):
        """Remove invalid characters from filename."""
        invalid_chars = '<>:"/\\|?*'
        for char in invalid_chars:
            filename = filename.replace(char, '_')
        return filename
    
    @staticmethod
    def get_video_extension(mime_type):
        """Get file extension from MIME type."""
        mime_to_ext = {
            'video/mp4': '.mp4',
            'video/mpeg': '.mpeg',
            'video/quicktime': '.mov',
            'video/x-msvideo': '.avi',
            'video/x-matroska': '.mkv',
            'video/webm': '.webm',
        }
        return mime_to_ext.get(mime_type, '.mp4')
    
    async def download_all_videos(self, channel_url, limit=None, max_concurrent=3):
        """
        Download all videos from a channel.
        
        Args:
            channel_url: URL or username of the Telegram channel
            limit: Maximum number of videos to download (None for all)
            max_concurrent: Maximum number of concurrent downloads (default: 3)
        """
        entity = await self.get_channel_info(channel_url)
        if not entity:
            return
        
        channel_name = entity.title if hasattr(entity, 'title') else 'unknown_channel'
        
        print(f"\n🔍 Scanning for videos in the channel...")
        
        # Create semaphore for controlled concurrency
        semaphore = asyncio.Semaphore(max_concurrent)
        
        # Collect all video messages
        video_messages = []
        video_count = 0
        
        async for message in self.client.iter_messages(entity, limit=limit):
            if message.media and isinstance(message.media, MessageMediaDocument):
                # Check if it's a video
                if message.media.document.mime_type and message.media.document.mime_type.startswith('video/'):
                    video_messages.append(message)
                    video_count += 1
        
        print(f"\n📊 Found {video_count} video(s)")
        
        if video_count == 0:
            print("No videos found in this channel.")
            return
        
        print(f"⚡ Starting downloads with {max_concurrent} concurrent downloads...\n")
        
        # Download videos concurrently
        tasks = [
            self.download_video(msg, channel_name, semaphore)
            for msg in video_messages
        ]
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Summary
        successful = sum(1 for r in results if r is True)
        print(f"\n{'='*50}")
        print(f"📦 Download Summary:")
        print(f"   Total videos found: {video_count}")
        print(f"   Successfully downloaded: {successful}")
        print(f"   Download location: {self.download_path / self.sanitize_filename(channel_name)}")
        print(f"{'='*50}")
    
    async def close(self):
        """Disconnect from Telegram."""
        await self.client.disconnect()


async def main():
    parser = argparse.ArgumentParser(
        description='Download videos from public Telegram channels',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python telegram_downloader.py https://t.me/example_channel
  python telegram_downloader.py @example_channel --limit 10
  python telegram_downloader.py https://t.me/example_channel --concurrent 5
  
Note: You need to provide API credentials via config.py or environment variables
        """
    )
    
    parser.add_argument('channel', help='Channel URL (https://t.me/channel_name) or username (@channel_name)')
    parser.add_argument('--limit', type=int, default=None, help='Maximum number of messages to scan (default: all)')
    parser.add_argument('--concurrent', type=int, default=3, help='Number of concurrent downloads (default: 3)')
    
    args = parser.parse_args()
    
    # Get API credentials
    api_id = None
    api_hash = None
    
    # Try to import from config.py
    try:
        from config import API_ID, API_HASH
        api_id = API_ID
        api_hash = API_HASH
    except ImportError:
        pass
    
    # Try environment variables if config.py not found
    if not api_id:
        api_id = os.getenv('TELEGRAM_API_ID')
        api_hash = os.getenv('TELEGRAM_API_HASH')
    
    if not api_id or not api_hash:
        print("❌ Error: API credentials not found!")
        print("\nPlease either:")
        print("1. Create config.py with API_ID and API_HASH")
        print("2. Set TELEGRAM_API_ID and TELEGRAM_API_HASH environment variables")
        print("\nGet your API credentials from: https://my.telegram.org/apps")
        sys.exit(1)
    
    # Initialize downloader
    downloader = TelegramVideoDownloader(int(api_id), api_hash)
    
    try:
        await downloader.connect()
        await downloader.download_all_videos(
            args.channel,
            limit=args.limit,
            max_concurrent=args.concurrent
        )
    except KeyboardInterrupt:
        print("\n\n⚠️  Download interrupted by user")
    except Exception as e:
        print(f"\n❌ Error: {e}")
    finally:
        await downloader.close()


if __name__ == '__main__':
    asyncio.run(main())
