#!/usr/bin/env python3
"""
Instagram Profile Data Downloader

This script downloads posts and metadata from an Instagram profile
for the last 2 years using the Instaloader library.

Usage:
    python instagram_downloader.py

Requirements:
    - instaloader
    - Python 3.6+

Author: AI Assistant
"""

import instaloader
import os
import sys
import getpass
from datetime import datetime, timedelta
import json
import logging
from pathlib import Path
from typing import Optional, List, Dict, Any

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('instagram_downloader.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

# Load environment variables from .env file if it exists
try:
    from dotenv import load_dotenv
    load_dotenv()
    logger.info("Loaded environment variables from .env file")
except ImportError:
    logger.warning("python-dotenv not installed. Install with: pip install python-dotenv")

class InstagramDownloader:
    def __init__(self, username: str, download_dir: str = "downloads", login_username: Optional[str] = None):
        """
        Initialize the Instagram downloader.

        Args:
            username: Instagram username to download from (without @)
            download_dir: Directory to save downloaded content
            login_username: Instagram username to login with (optional)
        """
        self.username = username
        self.download_dir = Path(download_dir)
        self.login_username = login_username
        self.is_logged_in = False

        # Initialize Instaloader with enhanced settings
        self.loader = instaloader.Instaloader(
            download_pictures=True,
            download_videos=True,
            download_video_thumbnails=False,
            download_geotags=True,
            download_comments=True,
            save_metadata=True,
            compress_json=False,
            filename_pattern="{date_utc}_{typename}_{shortcode}",
            post_metadata_txt_pattern="",  # Disable default metadata files
            storyitem_metadata_txt_pattern=""
        )

        # Create download directory
        self.download_dir.mkdir(exist_ok=True)

        # Calculate date range (last 2 years)
        self.two_years_ago = datetime.now() - timedelta(days=730)

        # Rate limiting settings
        self.request_delay = 2  # seconds between requests
        self.last_request_time = datetime.now()

        # Login if credentials provided
        if self.login_username:
            self.login()

    def rate_limit_wait(self):
        """
        Implement rate limiting to respect Instagram's limits.
        """
        import time
        elapsed = (datetime.now() - self.last_request_time).total_seconds()
        if elapsed < self.request_delay:
            wait_time = self.request_delay - elapsed
            logger.info(f"Rate limiting: waiting {wait_time:.1f} seconds")
            time.sleep(wait_time)
        self.last_request_time = datetime.now()

    def login(self) -> bool:
        """
        Login to Instagram to access more data.

        Returns:
            bool: True if login successful, False otherwise
        """
        try:
            # Try to get password from environment variables first
            password = os.getenv('INSTAGRAM_PASSWORD')

            # If not found, prompt for password securely
            if not password:
                logger.info("Instagram password not found in environment variables.")
                password = getpass.getpass(f"Enter password for Instagram account '{self.login_username}': ")

            if not password:
                logger.warning("No password provided. Continuing without login.")
                return False

            logger.info(f"Logging in as: {self.login_username}")
            self.loader.login(self.login_username, password)

            # Verify login by checking if we can access the profile
            try:
                test_profile = instaloader.Profile.from_username(self.loader.context, self.login_username)
                self.is_logged_in = True
                logger.info(f"Successfully logged in as: {self.login_username}")
                return True
            except Exception as e:
                logger.error(f"Login verification failed: {e}")
                return False

        except instaloader.exceptions.BadCredentialsException:
            logger.error("Invalid login credentials provided.")
            return False
        except instaloader.exceptions.TwoFactorAuthRequiredException:
            logger.error("Two-factor authentication required. Please disable 2FA or use a different account.")
            return False
        except Exception as e:
            logger.error(f"Login failed: {e}")
            return False

    def get_enhanced_post_data(self, post) -> Dict[str, Any]:
        """
        Get enhanced post data including detailed comments, likes, and analytics.

        Args:
            post: Instaloader Post object

        Returns:
            Dict containing comprehensive post data
        """
        post_data = {
            "shortcode": post.shortcode,
            "date_utc": post.date_utc.isoformat(),
            "typename": post.typename,
            "caption": post.caption,
            "location": post.location.name if post.location else None,
            "likes": post.likes,
            "comments_count": post.comments,
            "is_video": post.is_video,
            "video_duration": post.video_duration,
            "video_view_count": post.video_view_count if hasattr(post, 'video_view_count') else None,
            "tagged_users": [user.username for user in post.tagged_users] if post.tagged_users else [],
            "hashtags": post.caption_hashtags if hasattr(post, 'caption_hashtags') else [],
            "accessibility_caption": getattr(post, 'accessibility_caption', None),
            "is_sponsored": getattr(post, 'is_sponsored', False),
            "sponsor_users": [user.username for user in getattr(post, 'sponsor_users', [])] if hasattr(post, 'sponsor_users') else []
        }

        # Add media URLs
        if hasattr(post, 'url'):
            post_data["media_url"] = post.url
        if hasattr(post, 'video_url'):
            post_data["video_url"] = post.video_url

        # Enhanced aggregate data only available when logged in
        if self.is_logged_in:
            try:
                # Get aggregate engagement metrics (no detailed comments/likers)
                engagement_data = self.get_aggregate_engagement_data(post)
                post_data.update(engagement_data)

                # Calculate engagement rate
                post_data["engagement_rate"] = self.calculate_engagement_rate(post)

            except Exception as e:
                logger.warning(f"Could not fetch enhanced data for post {post.shortcode}: {e}")

        return post_data

    def get_aggregate_engagement_data(self, post) -> Dict[str, Any]:
        """
        Get aggregate engagement metrics without fetching detailed content.

        Args:
            post: Instaloader Post object

        Returns:
            Dict containing aggregate engagement data
        """
        engagement_data = {}

        try:
            # Get basic engagement counts (already included in main data)
            engagement_data["total_likes"] = post.likes
            engagement_data["total_comments"] = post.comments

            # Calculate total engagement (likes + comments)
            engagement_data["total_engagement"] = post.likes + post.comments

            # Get video-specific metrics if available
            if hasattr(post, 'video_view_count') and post.video_view_count:
                engagement_data["video_views"] = post.video_view_count

                # Calculate video engagement rate if views are available
                if post.video_view_count > 0:
                    engagement_data["video_engagement_rate"] = round(
                        ((post.likes + post.comments) / post.video_view_count) * 100, 2
                    )

            # Get post type information
            engagement_data["post_type"] = post.typename

            # Get timestamp information
            engagement_data["posted_at_utc"] = post.date_utc.isoformat()
            engagement_data["posted_at_local"] = post.date_local.isoformat()

            # Get content metadata
            engagement_data["has_caption"] = bool(post.caption)
            engagement_data["caption_length"] = len(post.caption) if post.caption else 0

            # Get hashtag and mention counts
            if hasattr(post, 'caption_hashtags') and post.caption_hashtags:
                engagement_data["hashtag_count"] = len(post.caption_hashtags)
            else:
                engagement_data["hashtag_count"] = 0

            if post.tagged_users:
                engagement_data["tagged_users_count"] = len(post.tagged_users)
            else:
                engagement_data["tagged_users_count"] = 0

            # Get location data if available
            if post.location:
                engagement_data["has_location"] = True
                engagement_data["location_name"] = post.location.name
                engagement_data["location_slug"] = getattr(post.location, 'slug', None)
            else:
                engagement_data["has_location"] = False

        except Exception as e:
            logger.warning(f"Could not fetch aggregate data for post {post.shortcode}: {e}")

        return engagement_data

    def calculate_engagement_rate(self, post) -> float:
        """
        Calculate engagement rate for a post.

        Args:
            post: Instaloader Post object

        Returns:
            Engagement rate as percentage
        """
        try:
            # Get follower count from profile (we'll need to store this)
            if hasattr(self, 'profile_followers') and self.profile_followers > 0:
                total_engagement = post.likes + post.comments
                engagement_rate = (total_engagement / self.profile_followers) * 100
                return round(engagement_rate, 2)
        except Exception as e:
            logger.warning(f"Could not calculate engagement rate for post {post.shortcode}: {e}")

        return 0.0

    def download_profile_data(self):
        """
        Download profile information and posts from the last 2 years with enhanced data collection.
        """
        try:
            logger.info(f"Starting download for profile: {self.username}")
            if self.is_logged_in:
                logger.info("Logged in - collecting aggregate engagement metrics (likes, comments, engagement rates)")
            else:
                logger.info("Not logged in - collecting basic data only")

            # Get profile
            profile = instaloader.Profile.from_username(self.loader.context, self.username)

            # Store follower count for engagement calculations
            self.profile_followers = profile.followers

            # Save profile metadata
            self.save_profile_info(profile)

            # Download posts
            posts_downloaded = 0
            posts_skipped = 0

            # First, count total posts to process for progress tracking
            print("🔍 Scanning posts to determine total count...")
            logger.info("Scanning posts to determine total count...")
            total_posts_to_process = 0
            scan_count = 0

            for post in profile.get_posts():
                post_date = post.date_utc.replace(tzinfo=None)
                scan_count += 1

                # Show scanning progress every 50 posts
                if scan_count % 50 == 0:
                    print(f"📊 Scanned {scan_count} posts...")

                if post_date >= self.two_years_ago:
                    total_posts_to_process += 1
                else:
                    break

            print(f"✅ Found {total_posts_to_process} posts to process from the last 2 years")
            logger.info(f"Found {total_posts_to_process} posts to process from the last 2 years")
            print("🚀 Starting download process...")
            logger.info("Starting download process...")

            # Reset the iterator to start downloading
            posts_processed = 0

            for post in profile.get_posts():
                post_date = post.date_utc.replace(tzinfo=None)

                if post_date >= self.two_years_ago:
                    posts_processed += 1

                    try:
                        # Show progress
                        progress_percent = (posts_processed / total_posts_to_process) * 100
                        logger.info(f"[{posts_processed}/{total_posts_to_process}] ({progress_percent:.1f}%) Downloading post: {post.shortcode} from {post_date}")

                        # Apply rate limiting before downloading
                        self.rate_limit_wait()

                        self.loader.download_post(post, target=self.download_dir / self.username)
                        posts_downloaded += 1

                        # Save enhanced metadata
                        self.save_enhanced_post_metadata(post)

                        # Show completion status
                        logger.info(f"✓ Post {posts_processed}/{total_posts_to_process} completed - {post.shortcode}")

                    except Exception as e:
                        logger.error(f"✗ Failed to download post {post.shortcode}: {e}")
                        posts_skipped += 1

                        # If we hit rate limits, wait longer
                        if "401" in str(e) or "rate limit" in str(e).lower():
                            logger.warning("Rate limit detected, waiting 60 seconds...")
                            import time
                            time.sleep(60)
                else:
                    logger.info(f"Skipping post from {post_date} (older than 2 years)")
                    break  # Posts are in chronological order, so we can break

            # Final status update
            success_rate = (posts_downloaded / total_posts_to_process) * 100 if total_posts_to_process > 0 else 0
            print(f"\n📊 Download Summary:")
            print(f"   ✅ Successfully downloaded: {posts_downloaded} posts")
            print(f"   ❌ Skipped/failed: {posts_skipped} posts")
            print(f"   📈 Success rate: {success_rate:.1f}%")
            print(f"   🎯 Total processed: {posts_processed}/{total_posts_to_process}")

            logger.info(f"Download completed. Downloaded: {posts_downloaded}, Skipped: {posts_skipped}")

            # Save summary statistics
            self.save_download_summary(posts_downloaded, posts_skipped)

        except instaloader.exceptions.ProfileNotExistsException:
            logger.error(f"Profile '{self.username}' does not exist")
            sys.exit(1)
        except instaloader.exceptions.PrivateProfileNotFollowedException:
            logger.error(f"Profile '{self.username}' is private and cannot be accessed")
            logger.info("Try logging in with an account that follows this profile")
            sys.exit(1)
        except Exception as e:
            logger.error(f"An error occurred: {e}")
            sys.exit(1)

    def save_profile_info(self, profile):
        """
        Save profile information to a JSON file.

        Args:
            profile: Instaloader Profile object
        """
        profile_data = {
            "username": profile.username,
            "full_name": profile.full_name,
            "biography": profile.biography,
            "external_url": profile.external_url,
            "followers": profile.followers,
            "followees": profile.followees,
            "mediacount": profile.mediacount,
            "is_private": profile.is_private,
            "is_verified": profile.is_verified,
            "download_date": datetime.now().isoformat(),
            "download_criteria": "last_2_years"
        }

        profile_file = self.download_dir / f"{self.username}_profile.json"
        with open(profile_file, 'w', encoding='utf-8') as f:
            json.dump(profile_data, f, indent=2, ensure_ascii=False)

        logger.info(f"Profile information saved to {profile_file}")

    def save_enhanced_post_metadata(self, post):
        """
        Save enhanced post metadata including comments, likers, and analytics.

        Args:
            post: Instaloader Post object
        """
        # Get enhanced post data
        post_data = self.get_enhanced_post_data(post)

        metadata_file = self.download_dir / f"{self.username}_enhanced_posts_metadata.json"

        # Read existing metadata or create new file
        if metadata_file.exists():
            with open(metadata_file, 'r', encoding='utf-8') as f:
                existing_data = json.load(f)
        else:
            existing_data = {"posts": []}

        # Add new post data
        existing_data["posts"].append(post_data)

        # Save updated metadata
        with open(metadata_file, 'w', encoding='utf-8') as f:
            json.dump(existing_data, f, indent=2, ensure_ascii=False)

    def save_download_summary(self, posts_downloaded: int, posts_skipped: int):
        """
        Save download summary and statistics.

        Args:
            posts_downloaded: Number of posts successfully downloaded
            posts_skipped: Number of posts skipped due to errors
        """
        summary_data = {
            "download_timestamp": datetime.now().isoformat(),
            "target_profile": self.username,
            "login_status": self.is_logged_in,
            "login_username": self.login_username if self.is_logged_in else None,
            "time_range": {
                "start_date": self.two_years_ago.isoformat(),
                "end_date": datetime.now().isoformat(),
                "years_back": 2
            },
            "statistics": {
                "posts_downloaded": posts_downloaded,
                "posts_skipped": posts_skipped,
                "total_posts_processed": posts_downloaded + posts_skipped,
                "success_rate": round((posts_downloaded / (posts_downloaded + posts_skipped)) * 100, 2) if (posts_downloaded + posts_skipped) > 0 else 0
            },
            "features_used": {
                "enhanced_comments": self.is_logged_in,
                "likers_data": self.is_logged_in,
                "engagement_rates": self.is_logged_in,
                "replies_data": self.is_logged_in
            }
        }

        summary_file = self.download_dir / f"{self.username}_download_summary.json"
        with open(summary_file, 'w', encoding='utf-8') as f:
            json.dump(summary_data, f, indent=2, ensure_ascii=False)

        logger.info(f"Download summary saved to {summary_file}")

    def save_post_metadata(self, post):
        """
        Legacy method - kept for backward compatibility.
        Use save_enhanced_post_metadata instead.
        """
        self.save_enhanced_post_metadata(post)

def main():
    """
    Main function to run the Instagram downloader with login support and progress tracking.
    """
    import time
    start_time = time.time()

    # Configuration
    TARGET_USERNAME = "caffeborbone"  # Remove @ from the URL
    DOWNLOAD_DIR = "instagram_downloads"

    # Login configuration - set to None to skip login, or provide username
    LOGIN_USERNAME = os.getenv('INSTAGRAM_USERNAME')  # Can be set via environment variable

    print("🚀 Instagram Profile Data Downloader")
    print("=" * 60)
    print(f"📍 Target Profile: {TARGET_USERNAME}")
    print(f"📁 Download Directory: {DOWNLOAD_DIR}")
    print(f"⏰ Time Range: Last 2 years (since {(datetime.now() - timedelta(days=730)):%Y-%m-%d})")

    if LOGIN_USERNAME:
        print(f"🔐 Login Account: {LOGIN_USERNAME}")
        print("📊 Enhanced data collection: ENABLED (aggregate engagement metrics)")
    else:
        print("📊 Enhanced data collection: DISABLED")
        print("💡 Tip: Set INSTAGRAM_USERNAME environment variable for enhanced features")

    print("=" * 60)
    print("🔄 Initializing...")

    # Create downloader instance with optional login
    downloader = InstagramDownloader(TARGET_USERNAME, DOWNLOAD_DIR, LOGIN_USERNAME)

    print("📥 Starting download process...")
    print("-" * 60)

    # Start download with timing
    download_start = time.time()
    downloader.download_profile_data()
    download_end = time.time()

    # Final summary with timing
    total_time = download_end - start_time
    download_time = download_end - download_start

    print("\n" + "=" * 60)
    print("✅ Script execution completed!")
    print(f"⏱️  Download time: {download_time:.1f} seconds")
    print(f"📊 Total execution time: {total_time:.1f} seconds")
    print("=" * 60)

if __name__ == "__main__":
    main()
