#!/usr/bin/env python3
"""
Instagram Scraper for Caffe Borbone
Extracts posts from the last 2 years with media, captions, comments, and interactions.
Handles timeouts, interruptions, and exports data in readable format for analysis.
"""

import instaloader
import json
import datetime
import os
import sys
import time
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional
import signal
import pickle

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('instagram_scraper.log', encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

# Handle Unicode encoding issues on Windows
import sys
if sys.platform.startswith('win'):
    # Force UTF-8 encoding for stdout on Windows
    sys.stdout.reconfigure(encoding='utf-8')

class InstagramScraper:
    def __init__(self, username: str = "caffeborbone", output_dir: str = "instagram_data"):
        self.username = username
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        # Initialize Instaloader with conservative settings
        self.L = instaloader.Instaloader(
            download_pictures=True,
            download_videos=True,
            download_video_thumbnails=True,
            download_comments=True,
            download_geotags=True,
            dirname_pattern=str(self.output_dir / "{profile}"),
            filename_pattern="{date_utc:%Y-%m-%d}_{shortcode}",
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            max_connection_attempts=5,
            request_timeout=60
        )
        
        # State management for resume functionality
        self.state_file = self.output_dir / "scraper_state.pkl"
        self.processed_posts = self.load_state()
        
        # Calculate date threshold (2 years ago)
        self.date_threshold = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=730)
        
        # Setup signal handlers for graceful interruption (Windows compatible)
        try:
            signal.signal(signal.SIGINT, self.signal_handler)
            signal.signal(signal.SIGTERM, self.signal_handler)
        except (AttributeError, OSError):
            # Windows doesn't support SIGTERM, that's okay
            pass
        
    def load_state(self) -> set:
        """Load previously processed posts from state file."""
        if self.state_file.exists():
            try:
                with open(self.state_file, 'rb') as f:
                    return pickle.load(f)
            except Exception as e:
                logger.warning(f"Could not load state file: {e}")
        return set()
    
    def save_state(self):
        """Save current state to file."""
        try:
            with open(self.state_file, 'wb') as f:
                pickle.dump(self.processed_posts, f)
        except Exception as e:
            logger.error(f"Could not save state: {e}")
    
    def signal_handler(self, signum, frame):
        """Handle interruption signals gracefully."""
        logger.info(f"Received signal {signum}. Saving state and exiting gracefully...")
        self.save_state()
        sys.exit(0)
    
    def extract_post_data(self, post) -> Dict[str, Any]:
        """Extract comprehensive data from a single post."""
        try:
            # Basic post information
            post_data = {
                "id": post.mediaid,
                "shortcode": post.shortcode,
                "permalink": f"https://www.instagram.com/p/{post.shortcode}/",
                "taken_at_utc": post.date_utc.isoformat() if post.date_utc else None,
                "taken_at_local": post.date_local.isoformat() if post.date_local else None,
                "caption": post.caption or "",
                "is_video": post.is_video,
                "is_sidecar": post.typename == "GraphSidecar",
                "typename": post.typename,
                "likes": post.likes,
                "comments": post.comments,
                "hashtags": list(post.caption_hashtags) if post.caption else [],
                "mentions": list(post.caption_mentions) if post.caption else [],
                "location": {
                    "name": getattr(post.location, "name", None),
                    "id": getattr(post.location, "id", None),
                    "lat": getattr(post.location, "lat", None),
                    "lng": getattr(post.location, "lng", None)
                } if post.location else None,
                "tagged_users": [user.username for user in post.tagged_users] if hasattr(post, 'tagged_users') else [],
                "media_files": []
            }
            
            # Extract media file information
            if hasattr(post, 'url') and post.url:
                post_data["media_files"].append({
                    "type": "main",
                    "url": post.url,
                    "filename": f"{post.date_utc:%Y-%m-%d}_{post.shortcode}.{'mp4' if post.is_video else 'jpg'}"
                })
            
            # Extract sidecar media if present
            if hasattr(post, 'get_sidecar_nodes'):
                try:
                    for i, node in enumerate(post.get_sidecar_nodes()):
                        media_info = {
                            "type": "sidecar",
                            "index": i,
                            "is_video": node.is_video,
                            "url": node.display_url,
                            "filename": f"{post.date_utc:%Y-%m-%d}_{post.shortcode}_sidecar_{i}.{'mp4' if node.is_video else 'jpg'}"
                        }
                        post_data["media_files"].append(media_info)
                except Exception as e:
                    logger.warning(f"Could not extract sidecar media for post {post.shortcode}: {e}")
            
            # Extract comments
            post_data["comment_data"] = []
            try:
                for comment in post.get_comments():
                    comment_data = {
                        "id": comment.id,
                        "text": comment.text,
                        "created_at_utc": comment.created_at_utc.isoformat() if comment.created_at_utc else None,
                        "owner": {
                            "username": comment.owner.username,
                            "full_name": comment.owner.full_name,
                            "is_verified": comment.owner.is_verified,
                            "is_private": comment.owner.is_private
                        },
                        "likes": getattr(comment, 'likes', 0)
                    }
                    post_data["comment_data"].append(comment_data)
            except Exception as e:
                logger.warning(f"Could not extract comments for post {post.shortcode}: {e}")
            
            return post_data
            
        except Exception as e:
            logger.error(f"Error extracting data from post {getattr(post, 'shortcode', 'unknown')}: {e}")
            return None
    
    def scrape_profile(self) -> List[Dict[str, Any]]:
        """Scrape all posts from the profile within the last 2 years."""
        logger.info(f"Starting scrape for profile: {self.username}")
        logger.info(f"Date threshold: {self.date_threshold}")
        logger.info(f"Already processed posts: {len(self.processed_posts)}")
        
        try:
            # Get profile
            profile = instaloader.Profile.from_username(self.L.context, self.username)
            try:
                logger.info(f"Profile found: {profile.full_name} (@{profile.username})")
            except UnicodeEncodeError:
                # Fallback for Unicode issues
                safe_name = profile.full_name.encode('ascii', 'ignore').decode('ascii')
                logger.info(f"Profile found: {safe_name} (@{profile.username})")
            logger.info(f"Total posts: {profile.mediacount}")
            
            posts_data = []
            posts_processed = 0
            posts_skipped = 0
            
            # Iterate through posts
            for post in profile.get_posts():
                try:
                    # Check if post is within date range
                    if post.date_utc and post.date_utc < self.date_threshold:
                        logger.info(f"Reached posts older than 2 years. Stopping scrape.")
                        break
                    
                    # Check if already processed
                    if post.shortcode in self.processed_posts:
                        posts_skipped += 1
                        continue
                    
                    logger.info(f"Processing post: {post.shortcode} ({post.date_utc})")
                    
                    # Extract post data
                    post_data = self.extract_post_data(post)
                    if post_data:
                        posts_data.append(post_data)
                        self.processed_posts.add(post.shortcode)
                        posts_processed += 1
                        
                        # Save state periodically
                        if posts_processed % 10 == 0:
                            self.save_state()
                            logger.info(f"Progress: {posts_processed} posts processed, {posts_skipped} skipped")
                    
                    # Add delay to avoid rate limiting
                    time.sleep(3)
                    
                    # Check for rate limiting and handle gracefully
                    if posts_processed % 20 == 0:
                        logger.info(f"Taking a longer break after {posts_processed} posts...")
                        time.sleep(30)  # 30 second break every 20 posts
                    
                except instaloader.exceptions.ConnectionException as e:
                    logger.warning(f"Connection error for post {getattr(post, 'shortcode', 'unknown')}: {e}")
                    time.sleep(60)  # Wait longer on connection errors
                    continue
                except instaloader.exceptions.QueryReturnedNotFoundException as e:
                    logger.warning(f"Post not found: {e}")
                    continue
                except instaloader.exceptions.BadCredentialsException as e:
                    logger.error(f"Bad credentials or rate limited: {e}")
                    logger.info("Waiting 5 minutes before retrying...")
                    time.sleep(300)
                    continue
                except instaloader.exceptions.TwoFactorAuthRequiredException as e:
                    logger.error(f"Two-factor authentication required: {e}")
                    break
                except Exception as e:
                    logger.error(f"Unexpected error processing post: {e}")
                    time.sleep(30)
                    continue
            
            logger.info(f"Scraping completed. Processed: {posts_processed}, Skipped: {posts_skipped}")
            return posts_data
            
        except instaloader.exceptions.ProfileNotExistsException:
            logger.error(f"Profile {self.username} does not exist or is private")
            return []
        except Exception as e:
            logger.error(f"Error accessing profile {self.username}: {e}")
            return []
    
    def export_data(self, posts_data: List[Dict[str, Any]]):
        """Export scraped data in multiple formats for analysis."""
        logger.info(f"Exporting {len(posts_data)} posts to various formats...")
        
        # Export as JSON
        json_file = self.output_dir / "instagram_posts.json"
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(posts_data, f, ensure_ascii=False, indent=2)
        logger.info(f"Exported JSON data to: {json_file}")
        
        # Export summary statistics
        summary = self.generate_summary(posts_data)
        summary_file = self.output_dir / "summary_statistics.json"
        with open(summary_file, 'w', encoding='utf-8') as f:
            json.dump(summary, f, ensure_ascii=False, indent=2)
        logger.info(f"Exported summary to: {summary_file}")
        
        # Export CSV-like format for easy analysis
        csv_file = self.output_dir / "posts_analysis.csv"
        self.export_csv(posts_data, csv_file)
        logger.info(f"Exported CSV data to: {csv_file}")
        
        # Export captions only for text analysis
        captions_file = self.output_dir / "captions_only.txt"
        self.export_captions(posts_data, captions_file)
        logger.info(f"Exported captions to: {captions_file}")
    
    def generate_summary(self, posts_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate summary statistics for the scraped data."""
        if not posts_data:
            return {"error": "No posts data available"}
        
        total_posts = len(posts_data)
        total_likes = sum(post.get('likes', 0) for post in posts_data)
        total_comments = sum(post.get('comments', 0) for post in posts_data)
        
        # Date range
        dates = [post.get('taken_at_utc') for post in posts_data if post.get('taken_at_utc')]
        if dates:
            dates = [datetime.datetime.fromisoformat(date.replace('Z', '+00:00')) for date in dates]
            date_range = {
                "earliest": min(dates).isoformat(),
                "latest": max(dates).isoformat()
            }
        else:
            date_range = {"earliest": None, "latest": None}
        
        # Media type breakdown
        video_count = sum(1 for post in posts_data if post.get('is_video', False))
        photo_count = total_posts - video_count
        
        # Hashtag analysis
        all_hashtags = []
        for post in posts_data:
            all_hashtags.extend(post.get('hashtags', []))
        
        hashtag_freq = {}
        for hashtag in all_hashtags:
            hashtag_freq[hashtag] = hashtag_freq.get(hashtag, 0) + 1
        
        top_hashtags = sorted(hashtag_freq.items(), key=lambda x: x[1], reverse=True)[:10]
        
        return {
            "total_posts": total_posts,
            "date_range": date_range,
            "engagement": {
                "total_likes": total_likes,
                "total_comments": total_comments,
                "avg_likes_per_post": total_likes / total_posts if total_posts > 0 else 0,
                "avg_comments_per_post": total_comments / total_posts if total_posts > 0 else 0
            },
            "media_types": {
                "photos": photo_count,
                "videos": video_count,
                "sidecar_posts": sum(1 for post in posts_data if post.get('is_sidecar', False))
            },
            "top_hashtags": top_hashtags,
            "posts_with_location": sum(1 for post in posts_data if post.get('location')),
            "posts_with_mentions": sum(1 for post in posts_data if post.get('mentions'))
        }
    
    def export_csv(self, posts_data: List[Dict[str, Any]], csv_file: Path):
        """Export posts data in CSV format for easy analysis."""
        import csv
        
        with open(csv_file, 'w', newline='', encoding='utf-8') as f:
            if not posts_data:
                return
            
            # Define CSV headers
            fieldnames = [
                'id', 'shortcode', 'permalink', 'taken_at_utc', 'taken_at_local',
                'caption', 'is_video', 'is_sidecar', 'likes', 'comments',
                'hashtags', 'mentions', 'location_name', 'tagged_users',
                'media_count', 'comment_count'
            ]
            
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            
            for post in posts_data:
                row = {
                    'id': post.get('id'),
                    'shortcode': post.get('shortcode'),
                    'permalink': post.get('permalink'),
                    'taken_at_utc': post.get('taken_at_utc'),
                    'taken_at_local': post.get('taken_at_local'),
                    'caption': post.get('caption', '').replace('\n', ' ').replace('\r', ' '),
                    'is_video': post.get('is_video'),
                    'is_sidecar': post.get('is_sidecar'),
                    'likes': post.get('likes'),
                    'comments': post.get('comments'),
                    'hashtags': ';'.join(post.get('hashtags', [])),
                    'mentions': ';'.join(post.get('mentions', [])),
                    'location_name': post.get('location', {}).get('name') if post.get('location') else '',
                    'tagged_users': ';'.join(post.get('tagged_users', [])),
                    'media_count': len(post.get('media_files', [])),
                    'comment_count': len(post.get('comment_data', []))
                }
                writer.writerow(row)
    
    def export_captions(self, posts_data: List[Dict[str, Any]], captions_file: Path):
        """Export only captions for text analysis."""
        with open(captions_file, 'w', encoding='utf-8') as f:
            for post in posts_data:
                caption = post.get('caption', '')
                if caption:
                    f.write(f"=== Post: {post.get('shortcode')} ===\n")
                    f.write(f"Date: {post.get('taken_at_utc')}\n")
                    f.write(f"Caption: {caption}\n")
                    f.write(f"Hashtags: {', '.join(post.get('hashtags', []))}\n")
                    f.write(f"Mentions: {', '.join(post.get('mentions', []))}\n")
                    f.write("-" * 50 + "\n\n")
    
    def run(self):
        """Main execution method."""
        try:
            logger.info("Starting Instagram scraper...")
            
            # Scrape posts
            posts_data = self.scrape_profile()
            
            if posts_data:
                # Export data
                self.export_data(posts_data)
                
                # Final state save
                self.save_state()
                
                logger.info("Scraping completed successfully!")
                logger.info(f"Total posts processed: {len(posts_data)}")
                logger.info(f"Data exported to: {self.output_dir}")
            else:
                logger.warning("No posts were scraped.")
                
        except KeyboardInterrupt:
            logger.info("Scraping interrupted by user. Saving state...")
            self.save_state()
        except Exception as e:
            logger.error(f"Unexpected error during scraping: {e}")
            self.save_state()
            raise

def main():
    """Main function to run the scraper."""
    scraper = InstagramScraper(username="caffeborbone")
    scraper.run()

if __name__ == "__main__":
    main()
