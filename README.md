<<<<<<< HEAD
# Instagram Profile Data Downloader

A Python script that downloads posts and metadata from Instagram profiles using the Instaloader library. This script specifically downloads content from the last 2 years.

## Features

- Downloads posts (images and videos) from Instagram profiles
- Filters posts to only include those from the last 2 years
- **NEW: Login support for enhanced data collection**
- **When logged in:** Downloads detailed comments, likers list, engagement rates
- **When logged in:** Includes comment replies, sponsor information, accessibility data
- Saves comprehensive metadata for each post
- Downloads profile information
- Handles private profiles and error cases gracefully
- Comprehensive logging for monitoring progress
- Secure credential management via environment variables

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
   cp sample_env.txt .env
   # OR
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
=======
# Instagram Scraper for Caffe Borbone

This script extracts Instagram posts from the last 2 years from the [@caffeborbone](https://www.instagram.com/caffeborbone/?hl=en) account, including media files, captions, comments, and user interactions.

## Features

- **Comprehensive Data Extraction**: Downloads images, videos, captions, comments, hashtags, mentions, and location data
- **Resume Functionality**: Can resume from where it left off if interrupted
- **Rate Limiting**: Built-in delays to avoid Instagram's rate limits
- **Error Handling**: Robust error handling for network issues and timeouts
- **Multiple Export Formats**: JSON, CSV, and text files for different analysis needs
- **Progress Tracking**: Detailed logging and progress updates

## Installation

1. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Verify installation**:
   ```bash
   python -c "import instaloader; print('Instaloader installed successfully')"
   ```

## Usage

### Basic Usage

Run the scraper with default settings:

```bash
python instagram_scraper.py
```

### Custom Configuration

You can modify the script to change:
- Username (currently set to "caffeborbone")
- Output directory (currently "instagram_data")
- Date range (currently last 2 years)
- Rate limiting delays

## Output Files

The script creates several files in the `instagram_data` directory:

### 1. `instagram_posts.json`
Complete structured data for all posts including:
- Post metadata (ID, shortcode, dates, etc.)
- Captions and hashtags
- Engagement metrics (likes, comments)
- Media file information
- Comment data with user information
- Location data

### 2. `summary_statistics.json`
High-level statistics including:
- Total posts and date range
- Engagement metrics (total/average likes and comments)
- Media type breakdown (photos vs videos)
- Top hashtags
- Posts with location/mentions

### 3. `posts_analysis.csv`
CSV format for easy spreadsheet analysis with columns:
- Post ID, shortcode, permalink
- Dates (UTC and local)
- Caption text
- Media type flags
- Engagement metrics
- Hashtags and mentions
- Location information

### 4. `captions_only.txt`
Plain text file with all captions for text analysis:
- Post shortcode and date
- Full caption text
- Hashtags and mentions
- Separated by dividers for easy parsing

### 5. Media Files
Actual image and video files downloaded to:
- `instagram_data/caffeborbone/` directory
- Named with date and shortcode pattern

### 6. `scraper_state.pkl`
Internal state file for resume functionality (can be deleted to start fresh)

### 7. `instagram_scraper.log`
Detailed log file with progress and error information

## Handling Interruptions

The script handles interruptions gracefully:

- **Ctrl+C**: Saves current state and exits cleanly
- **Network errors**: Automatically retries with exponential backoff
- **Rate limiting**: Built-in delays and retry logic
- **Resume**: Run the script again to continue from where it left off

## Rate Limiting and Best Practices

- **2-second delay** between requests to avoid rate limiting
- **30-second timeout** for network requests
- **3 connection attempts** per request
- **Conservative user agent** to appear as regular browser
>>>>>>> 3400d6d732d268a14047f6bb434e2c426f2804bc

## Troubleshooting

### Common Issues

<<<<<<< HEAD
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
- Python 3.6+ (comes with most modern Python installations)

## License

This script is provided as-is for educational and personal use. Please respect Instagram's Terms of Service and the content creators whose material you download.

## Contributing

Feel free to modify and improve this script for your needs. Pull requests and issues are welcome.
=======
1. **"Profile does not exist"**: Check if the account is public and the username is correct
2. **Connection errors**: May indicate rate limiting - wait and retry
3. **Permission errors**: Ensure write permissions in the output directory
4. **Memory issues**: For large accounts, the script processes posts incrementally

### Rate Limiting Solutions

If you encounter rate limiting:
1. Increase delays in the script (modify `time.sleep(2)` values)
2. Use a VPN or different network
3. Run during off-peak hours
4. Consider logging in (requires additional setup)

## Data Analysis Examples

### Python Analysis Script

```python
import json
import pandas as pd

# Load the scraped data
with open('instagram_data/instagram_posts.json', 'r', encoding='utf-8') as f:
    posts = json.load(f)

# Convert to DataFrame for analysis
df = pd.DataFrame(posts)

# Basic statistics
print(f"Total posts: {len(df)}")
print(f"Average likes: {df['likes'].mean():.0f}")
print(f"Average comments: {df['comments'].mean():.0f}")

# Top hashtags
all_hashtags = []
for hashtags in df['hashtags']:
    all_hashtags.extend(hashtags)

hashtag_counts = pd.Series(all_hashtags).value_counts()
print("Top hashtags:", hashtag_counts.head(10))
```

### Excel Analysis

1. Open `posts_analysis.csv` in Excel
2. Use pivot tables for engagement analysis
3. Create charts for trends over time
4. Filter by hashtags or media types

## Legal and Ethical Considerations

- **Respect Terms of Service**: Instagram's ToS should be reviewed
- **Rate Limiting**: Built-in delays help avoid overwhelming servers
- **Data Usage**: Only use for legitimate analysis purposes
- **Attribution**: Always credit original content creators
- **Privacy**: Be mindful of personal information in comments

## Technical Details

- **Library**: Uses [Instaloader](https://instaloader.github.io/) for reliable Instagram access
- **Python Version**: Compatible with Python 3.6+
- **Dependencies**: Minimal dependencies for easy deployment
- **Cross-platform**: Works on Windows, macOS, and Linux

## Support

For issues or questions:
1. Check the log file for detailed error messages
2. Verify Instagram account accessibility
3. Ensure stable internet connection
4. Consider running during off-peak hours

---

**Note**: This tool is for educational and research purposes. Always respect Instagram's Terms of Service and local laws when scraping data.
>>>>>>> 3400d6d732d268a14047f6bb434e2c426f2804bc
