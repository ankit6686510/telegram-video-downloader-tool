# Telegram Video Downloader

A Python script to download all videos from public Telegram channels with faster download speeds through concurrent downloads.

## Features

✅ **Download all videos** from public Telegram channels  
✅ **Concurrent downloads** for faster speed (configurable)  
✅ **Resume support** - skips already downloaded files  
✅ **Progress tracking** - see real-time download progress  
✅ **Organized downloads** - videos saved in channel-specific folders  
✅ **Original filenames** - preserves original file names when available  
✅ **Multiple formats** - supports MP4, MKV, AVI, WebM, and more  

## Requirements

- Python 3.7 or higher
- Active Telegram account
- Telegram API credentials (free)

## Installation

### Step 1: Clone or download this project

```bash
cd telegram_video_downloader
```

### Step 2: Install dependencies

```bash
pip install -r requirements.txt
```

Or install manually:
```bash
pip install telethon cryptg
```

**Note:** `cryptg` is optional but **highly recommended** for faster download speeds.

### Step 3: Get Telegram API Credentials

1. Go to https://my.telegram.org/apps
2. Log in with your phone number
3. Click on "API development tools"
4. Create a new application (you can use any name)
5. Copy your `api_id` and `api_hash`

### Step 4: Configure API Credentials

**Option A: Using config.py (Recommended)**

1. Copy the template file:
   ```bash
   cp config_template.py config.py
   ```

2. Edit `config.py` and add your credentials:
   ```python
   API_ID = 12345678  # Your API ID (number)
   API_HASH = 'your_api_hash_here'  # Your API Hash (string)
   ```

**Option B: Using Environment Variables**

Set environment variables:
```bash
export TELEGRAM_API_ID=12345678
export TELEGRAM_API_HASH='your_api_hash_here'
```

## Usage

### Basic Usage

Download all videos from a channel:
```bash
python telegram_downloader.py https://t.me/channel_name
```

Or using channel username:
```bash
python telegram_downloader.py @channel_name
```

### Advanced Options

**Limit number of messages to scan:**
```bash
python telegram_downloader.py https://t.me/channel_name --limit 100
```

**Adjust concurrent downloads** (default is 3):
```bash
python telegram_downloader.py https://t.me/channel_name --concurrent 5
```

**Combine options:**
```bash
python telegram_downloader.py @channel_name --limit 50 --concurrent 4
```

### First-Time Authentication

On first run, you'll need to authenticate:
1. Enter your phone number (with country code, e.g., +1234567890)
2. Enter the verification code sent to your Telegram app
3. If you have 2FA enabled, enter your password

The session will be saved, so you won't need to authenticate again.

## Download Location

Videos are downloaded to:
```
./downloads/<channel_name>/
```

Each channel gets its own folder for organization.

## Speed Optimization

For **maximum download speed**:

1. **Increase concurrent downloads** (but be reasonable):
   ```bash
   python telegram_downloader.py @channel --concurrent 5
   ```

2. **Install cryptg** (should be included in requirements.txt):
   ```bash
   pip install cryptg
   ```

3. **Use a good internet connection** - the script can utilize high bandwidth

4. **Recommended concurrent settings:**
   - Slow connection (< 10 Mbps): `--concurrent 2`
   - Medium connection (10-50 Mbps): `--concurrent 3-5`
   - Fast connection (> 50 Mbps): `--concurrent 5-10`

## Examples

```bash
# Download all videos from a news channel
python telegram_downloader.py https://t.me/technews

# Download last 20 videos with 4 concurrent downloads
python telegram_downloader.py @movieschannel --limit 20 --concurrent 4

# Download from a channel with custom username
python telegram_downloader.py @coolvideos
```

## Troubleshooting

### Error: "API credentials not found"
- Make sure you've created `config.py` with your API credentials
- Or set environment variables `TELEGRAM_API_ID` and `TELEGRAM_API_HASH`

### Error: "Cannot find entity for"
- Check that the channel URL or username is correct
- Ensure the channel is public (not private)
- Try using @ before the username: `@channelname`

### Slow download speeds
- Install `cryptg`: `pip install cryptg`
- Increase concurrent downloads: `--concurrent 5`
- Check your internet connection

### Downloads keep failing
- Reduce concurrent downloads: `--concurrent 2`
- Check if you have enough disk space
- Verify you have stable internet connection

## Privacy & Security

- Your API credentials are stored locally and never shared
- The script only accesses public channels
- Session data is stored locally in a `.session` file
- No data is sent to third parties

## Limitations

- Only works with **public** Telegram channels
- Cannot download from private channels or groups (unless you're a member)
- Download speed depends on:
  - Your internet connection
  - Telegram's server speed
  - Number of concurrent downloads

## File Structure

```
telegram_video_downloader/
├── telegram_downloader.py   # Main script
├── requirements.txt         # Python dependencies
├── config_template.py       # API credentials template
├── config.py               # Your API credentials (create this)
├── downloads/              # Downloaded videos (auto-created)
└── README.md               # This file
```

## License

This project is for educational purposes. Please respect content creators' rights and Telegram's Terms of Service.

## Tips

- Start with a small `--limit` to test before downloading everything
- The script skips already downloaded files, so it's safe to run multiple times
- Press `Ctrl+C` to stop downloads gracefully
- Videos are named with timestamps and message IDs for easy identification

## Contributing

Feel free to submit issues or pull requests for improvements!

---

**Happy downloading! 🚀**
