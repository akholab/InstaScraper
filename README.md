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

## Troubleshooting

### Common Issues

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
