# Instagram Profile Data Downloader

A Python script that downloads posts and metadata from Instagram profiles using the Instaloader library. This script specifically downloads content from the last 2 years.

## Features

- Downloads posts (images and videos) from Instagram profiles
- Filters posts to only include those from the last 2 years
- **NEW: Login support for enhanced data collection**
- **When logged in:** Downloads aggregate engagement metrics (likes, comments, engagement rates)
- **When logged in:** Includes video performance metrics, content analysis, location data
- Saves comprehensive metadata for each post
- Downloads profile information
- Handles private profiles and error cases gracefully
- Comprehensive logging for monitoring progress
- Secure credential management via environment variables
- **Progress tracking with real-time updates**

## Installation

1. **Clone or download the script files:**
   - `instagram_downloader.py`
   - `requirements.txt`

2. **Install dependencies:**
   ```bash
   # Activate your virtual environment first
   venv\Scripts\activate  # On Windows
   # or
   source venv/bin/activate  # On Linux/Mac

   pip install -r requirements.txt
   ```

## Login Setup (Enhanced Data Collection)

### Option 1: Environment Variables (Recommended)

1. **Create a `.env` file** in the project directory:
   ```bash
   cp env_template.txt .env
   ```

2. **Edit the `.env` file** with your Instagram credentials:
   ```env
   INSTAGRAM_USERNAME=your_actual_username
   INSTAGRAM_PASSWORD=your_actual_password
   ```

3. **Install python-dotenv** for environment variable loading:
   ```bash
   pip install python-dotenv
   ```

**⚠️ Rate Limiting Notice:** Instagram heavily restricts unauthenticated access. You MUST set up login credentials to avoid 401 errors and access enhanced data features.

### Option 2: System Environment Variables

Set environment variables in your system:
```bash
# Windows
set INSTAGRAM_USERNAME=your_username
set INSTAGRAM_PASSWORD=your_password

# Linux/Mac
export INSTAGRAM_USERNAME=your_username
export INSTAGRAM_PASSWORD=your_password
```

### Option 3: Manual Login (Interactive)

Run the script without setting environment variables, and it will prompt for credentials when needed.

## Usage

### Basic Usage (No Login)

```bash
python instagram_downloader.py
```

### Enhanced Usage (With Login)

```bash
# With environment variables set
python instagram_downloader.py
```

### Progress Indicators

The script provides detailed progress tracking:

```
🚀 Instagram Profile Data Downloader
============================================================
📍 Target Profile: caffeborbone
📁 Download Directory: instagram_downloads
⏰ Time Range: Last 2 years (since 2023-09-02)

🔍 Scanning posts to determine total count...
📊 Scanned 50 posts...
✅ Found 234 posts to process from the last 2 years
🚀 Starting download process...

[1/234] (0.4%) Downloading post: Cxxxxx from 2024-09-02 10:30:15
✓ Post 1/234 completed - Cxxxxx
[2/234] (0.9%) Downloading post: Cyyyyy from 2024-09-01 14:22:45
✓ Post 2/234 completed - Cyyyyy
...

📊 Download Summary:
   ✅ Successfully downloaded: 230 posts
   ❌ Skipped/failed: 4 posts
   📈 Success rate: 98.3%
   🎯 Total processed: 234/234

✅ Script execution completed!
⏱️  Download time: 45.2 seconds
📊 Total execution time: 52.8 seconds
```

## Data Collection Comparison

| Feature | Without Login | With Login |
|---------|---------------|------------|
| Basic post data | ✅ | ✅ |
| Images/Videos | ✅ | ✅ |
| Captions | ✅ | ✅ |
| Like counts | ✅ | ✅ |
| Comment counts | ✅ | ✅ |
| **Aggregate engagement metrics** | ❌ | ✅ |
| **Video engagement rates** | ❌ | ✅ |
| **Content analysis** (hashtags, mentions) | ❌ | ✅ |
| **Location data** | ❌ | ✅ |
| **Post performance analytics** | ❌ | ✅ |
| Private profile access | ❌ | ✅* |

*Requires following the private profile

### What the Script Does

1. **Downloads Profile Information:**
   - Username, full name, biography
   - Follower/following counts
   - Profile verification status
   - Saves to `{username}_profile.json`

2. **Downloads Posts:**
   - All posts from the last 2 years
   - Images and videos
   - Captions and metadata
   - **Aggregate engagement metrics** (when logged in):
     - Total likes and comments counts
     - Video view counts and engagement rates
     - Content analysis (hashtags, mentions, caption length)
     - Location data and post performance analytics

3. **Saves Metadata:**
   - Post date, likes, comments
   - Location data
   - Hashtags and tagged users
   - **Enhanced aggregate data** (when logged in):
     - Total engagement calculations
     - Video performance metrics
     - Content analysis statistics
   - Saves to `{username}_enhanced_posts_metadata.json`

### Output Structure

```
instagram_downloads/
├── caffeborbone_profile.json               # Profile information
├── caffeborbone_enhanced_posts_metadata.json # All posts with aggregate metrics
├── caffeborbone_download_summary.json       # Download statistics
├── caffeborbone/
│   ├── 2023-12-01_UTC_Image_Cxxxxx/        # Individual post folders
│   ├── 2023-11-28_UTC_Video_Cxxxxx/
│   └── ...
└── instagram_downloader.log                 # Execution log
```

## Configuration

### Changing the Target Profile

Edit the `TARGET_USERNAME` variable in the script:

```python
TARGET_USERNAME = "your_target_username"  # Without @
```

### Changing the Time Range

To modify the time range, edit the `timedelta(days=730)` in the `__init__` method:

```python
# For 1 year: timedelta(days=365)
# For 6 months: timedelta(days=180)
# For 1 month: timedelta(days=30)
self.two_years_ago = datetime.now() - timedelta(days=730)
```

### Changing Download Options

Modify the `Instaloader` initialization in `__init__`:

```python
self.loader = instaloader.Instaloader(
    download_pictures=True,           # Download images
    download_videos=True,             # Download videos
    download_video_thumbnails=False,  # Skip video thumbnails
    download_geotags=True,            # Download location data
    download_comments=True,           # Download comments
    save_metadata=True,               # Save JSON metadata
    compress_json=False,              # Don't compress JSON
    filename_pattern="{date_utc}_{typename}_{shortcode}"  # File naming
)
```

## Important Notes

### Instagram Limitations

- **Rate Limiting:** Instagram may limit download speed for large profiles
- **Private Profiles:** Cannot download from private profiles unless you follow them
- **Login Required:** For some content, you may need to log in (see Advanced Usage)

### Legal and Ethical Considerations

- Respect Instagram's Terms of Service
- Only download content you have permission to access
- Consider the privacy of content creators
- Use responsibly and ethically

## Advanced Usage

### Using with Instagram Login

For accessing private profiles or avoiding rate limits:

```python
# Add login credentials
self.loader.login('your_username', 'your_password')
```

**⚠️ Warning:** Storing passwords in code is insecure. Use environment variables or secure input methods.

### Custom Download Directory

```python
downloader = InstagramDownloader(TARGET_USERNAME, "custom_download_folder")
```

## Troubleshooting

### Common Issues

1. **401 Unauthorized / "Please wait a few minutes"**
   - **Cause:** Instagram blocks unauthenticated requests
   - **Solution:** Set up login credentials using the `.env` file
   - **Prevention:** Always use authenticated access for reliable data collection

2. **"Profile does not exist"**
   - Check the username spelling
   - Ensure the profile is public

3. **"Private profile" error**
   - Cannot download from private profiles
   - Log in with an account that follows the profile

4. **Rate limiting**
   - Script automatically implements 2-second delays between requests
   - If you hit limits, wait 60+ seconds before retrying
   - Consider using a VPN if persistent blocking occurs

5. **Permission errors**
   - Ensure write permissions in the download directory

6. **Two-Factor Authentication**
   - Disable 2FA on the account you use for data collection
   - Or use a dedicated account without 2FA

### Logs

Check `instagram_downloader.log` for detailed execution information and error messages.

### Rate Limiting Details

- **Unauthenticated:** Very restricted, often 401 errors
- **Authenticated:** More permissive but still limited
- **Script delays:** 2 seconds between posts, 1 second extra for enhanced data
- **Automatic recovery:** 60-second wait on rate limit detection

## Dependencies

- `instaloader>=4.14.0` - Main Instagram downloading library
- `python-dotenv>=1.0.0` - Environment variable loading
- Python 3.6+ (comes with most modern Python installations)

## License

This script is provided as-is for educational and personal use. Please respect Instagram's Terms of Service and the content creators whose material you download.

## Contributing

Feel free to modify and improve this script for your needs. Pull requests and issues are welcome.
