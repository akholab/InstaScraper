#!/usr/bin/env python3
"""
Alternative Instagram Scraper using RSSHub approach
Uses third-party mirrors to avoid Instagram's anti-scraping measures
"""

import requests
import json
import time
import logging
from pathlib import Path
from datetime import datetime, timedelta
import re
from typing import List, Dict, Any
import xml.etree.ElementTree as ET

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('rsshub_scraper.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class RSSHubInstagramScraper:
    def __init__(self, username: str = "caffeborbone", output_dir: str = "instagram_data"):
        self.username = username
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        # Multiple RSSHub endpoints to try
        self.endpoints = [
            f"https://rsshub.app/picnob/user/{username}",
            f"https://rsshub.app/instagram/user/{username}",
            f"https://rsshub.app/instagram/hashtag/{username}",
        ]
        
        # Alternative third-party services
        self.alternative_services = [
            f"https://feed43.com/{username}.xml",
            f"https://feedly.com/v3/streams/contents?streamId=feed%2Fhttps%3A%2F%2Fwww.instagram.com%2F{username}%2F",
        ]
        
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'application/rss+xml, application/xml, text/xml, */*',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
    
    def scrape_rsshub(self) -> List[Dict[str, Any]]:
        """Scrape using RSSHub endpoints."""
        posts_data = []
        
        for endpoint in self.endpoints:
            try:
                logger.info(f"Trying RSSHub endpoint: {endpoint}")
                response = self.session.get(endpoint, timeout=30)
                
                if response.status_code == 200:
                    logger.info(f"Successfully fetched data from {endpoint}")
                    posts = self.parse_rss_feed(response.text)
                    posts_data.extend(posts)
                    break
                else:
                    logger.warning(f"Failed to fetch from {endpoint}: {response.status_code}")
                    
            except Exception as e:
                logger.warning(f"Error with endpoint {endpoint}: {e}")
                continue
        
        return posts_data
    
    def parse_rss_feed(self, xml_content: str) -> List[Dict[str, Any]]:
        """Parse RSS/XML feed content."""
        posts = []
        
        try:
            root = ET.fromstring(xml_content)
            
            # Handle different RSS formats
            items = root.findall('.//item') or root.findall('.//entry')
            
            for item in items:
                post_data = self.extract_post_from_rss_item(item)
                if post_data:
                    posts.append(post_data)
                    
        except Exception as e:
            logger.error(f"Error parsing RSS feed: {e}")
        
        return posts
    
    def extract_post_from_rss_item(self, item) -> Dict[str, Any]:
        """Extract post data from RSS item."""
        try:
            # Extract basic information
            title = item.find('title')
            title_text = title.text if title is not None else ""
            
            link = item.find('link')
            link_text = link.text if link is not None else ""
            
            description = item.find('description')
            desc_text = description.text if description is not None else ""
            
            pub_date = item.find('pubDate')
            date_text = pub_date.text if pub_date is not None else ""
            
            # Extract shortcode from link
            shortcode = None
            if link_text:
                match = re.search(r'/p/([^/]+)/', link_text)
                if match:
                    shortcode = match.group(1)
            
            # Extract image URL from description
            image_url = None
            if desc_text:
                img_match = re.search(r'<img[^>]+src="([^"]+)"', desc_text)
                if img_match:
                    image_url = img_match.group(1)
            
            # Parse date
            parsed_date = None
            if date_text:
                try:
                    # Try different date formats
                    for fmt in ['%a, %d %b %Y %H:%M:%S %Z', '%Y-%m-%dT%H:%M:%SZ', '%Y-%m-%d %H:%M:%S']:
                        try:
                            parsed_date = datetime.strptime(date_text, fmt)
                            break
                        except ValueError:
                            continue
                except Exception:
                    pass
            
            return {
                "shortcode": shortcode,
                "title": title_text,
                "description": desc_text,
                "link": link_text,
                "image_url": image_url,
                "published_date": parsed_date.isoformat() if parsed_date else None,
                "source": "rsshub"
            }
            
        except Exception as e:
            logger.warning(f"Error extracting post from RSS item: {e}")
            return None
    
    def scrape_alternative_services(self) -> List[Dict[str, Any]]:
        """Try alternative scraping services."""
        posts_data = []
        
        for service_url in self.alternative_services:
            try:
                logger.info(f"Trying alternative service: {service_url}")
                response = self.session.get(service_url, timeout=30)
                
                if response.status_code == 200:
                    # Try to parse as JSON first
                    try:
                        data = response.json()
                        posts = self.parse_json_feed(data)
                        posts_data.extend(posts)
                        logger.info(f"Successfully parsed JSON from {service_url}")
                        break
                    except json.JSONDecodeError:
                        # Try as XML/RSS
                        posts = self.parse_rss_feed(response.text)
                        posts_data.extend(posts)
                        logger.info(f"Successfully parsed RSS from {service_url}")
                        break
                        
            except Exception as e:
                logger.warning(f"Error with service {service_url}: {e}")
                continue
        
        return posts_data
    
    def parse_json_feed(self, data: Dict) -> List[Dict[str, Any]]:
        """Parse JSON feed data."""
        posts = []
        
        try:
            # Handle different JSON feed formats
            items = data.get('items', []) or data.get('entries', []) or data.get('data', [])
            
            for item in items:
                post_data = self.extract_post_from_json_item(item)
                if post_data:
                    posts.append(post_data)
                    
        except Exception as e:
            logger.error(f"Error parsing JSON feed: {e}")
        
        return posts
    
    def extract_post_from_json_item(self, item: Dict) -> Dict[str, Any]:
        """Extract post data from JSON item."""
        try:
            return {
                "shortcode": item.get('shortcode'),
                "title": item.get('title', ''),
                "description": item.get('description', ''),
                "link": item.get('link', ''),
                "image_url": item.get('image_url') or item.get('media_url'),
                "published_date": item.get('published_date') or item.get('created_at'),
                "source": "json_feed"
            }
        except Exception as e:
            logger.warning(f"Error extracting post from JSON item: {e}")
            return None
    
    def scrape_web_scraping(self) -> List[Dict[str, Any]]:
        """Simple web scraping approach using requests."""
        posts_data = []
        
        try:
            # Try to scrape the profile page directly
            profile_url = f"https://www.instagram.com/{self.username}/"
            logger.info(f"Trying direct web scraping: {profile_url}")
            
            response = self.session.get(profile_url, timeout=30)
            
            if response.status_code == 200:
                # Extract data from the page
                posts = self.extract_posts_from_html(response.text)
                posts_data.extend(posts)
                logger.info(f"Successfully scraped {len(posts)} posts from HTML")
            else:
                logger.warning(f"Failed to scrape profile page: {response.status_code}")
                
        except Exception as e:
            logger.error(f"Error in web scraping: {e}")
        
        return posts_data
    
    def extract_posts_from_html(self, html_content: str) -> List[Dict[str, Any]]:
        """Extract posts from HTML content."""
        posts = []
        
        try:
            # Look for JSON data in script tags
            script_pattern = r'<script[^>]*>window\._sharedData\s*=\s*({.*?});</script>'
            match = re.search(script_pattern, html_content, re.DOTALL)
            
            if match:
                json_data = json.loads(match.group(1))
                # Extract posts from the JSON data
                posts = self.extract_posts_from_shared_data(json_data)
            
        except Exception as e:
            logger.warning(f"Error extracting posts from HTML: {e}")
        
        return posts
    
    def extract_posts_from_shared_data(self, data: Dict) -> List[Dict[str, Any]]:
        """Extract posts from Instagram's shared data."""
        posts = []
        
        try:
            # Navigate through the JSON structure to find posts
            entry_data = data.get('entry_data', {})
            profile_page = entry_data.get('ProfilePage', [{}])[0]
            user = profile_page.get('graphql', {}).get('user', {})
            media = user.get('edge_owner_to_timeline_media', {})
            edges = media.get('edges', [])
            
            for edge in edges:
                node = edge.get('node', {})
                post_data = {
                    "shortcode": node.get('shortcode'),
                    "title": "",
                    "description": node.get('edge_media_to_caption', {}).get('edges', [{}])[0].get('node', {}).get('text', ''),
                    "link": f"https://www.instagram.com/p/{node.get('shortcode')}/",
                    "image_url": node.get('display_url'),
                    "published_date": node.get('taken_at_timestamp'),
                    "likes": node.get('edge_liked_by', {}).get('count', 0),
                    "comments": node.get('edge_media_to_comment', {}).get('count', 0),
                    "source": "web_scraping"
                }
                posts.append(post_data)
                
        except Exception as e:
            logger.warning(f"Error extracting posts from shared data: {e}")
        
        return posts
    
    def run(self):
        """Run the scraper with multiple approaches."""
        logger.info(f"Starting RSSHub-based scraping for {self.username}")
        
        all_posts = []
        
        # Try RSSHub approach first
        logger.info("Trying RSSHub approach...")
        posts = self.scrape_rsshub()
        if posts:
            all_posts.extend(posts)
            logger.info(f"RSSHub approach found {len(posts)} posts")
        
        # Try alternative services
        if not all_posts:
            logger.info("Trying alternative services...")
            posts = self.scrape_alternative_services()
            if posts:
                all_posts.extend(posts)
                logger.info(f"Alternative services found {len(posts)} posts")
        
        # Try web scraping as last resort
        if not all_posts:
            logger.info("Trying web scraping approach...")
            posts = self.scrape_web_scraping()
            if posts:
                all_posts.extend(posts)
                logger.info(f"Web scraping found {len(posts)} posts")
        
        if all_posts:
            # Save the data
            self.save_data(all_posts)
            logger.info(f"Successfully scraped {len(all_posts)} posts")
        else:
            logger.warning("No posts were scraped from any method")
    
    def save_data(self, posts: List[Dict[str, Any]]):
        """Save scraped data to files."""
        # Save as JSON
        json_file = self.output_dir / "rsshub_posts.json"
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(posts, f, ensure_ascii=False, indent=2)
        logger.info(f"Saved {len(posts)} posts to {json_file}")
        
        # Save as CSV
        csv_file = self.output_dir / "rsshub_posts.csv"
        if posts:
            import csv
            with open(csv_file, 'w', newline='', encoding='utf-8') as f:
                fieldnames = ['shortcode', 'title', 'description', 'link', 'image_url', 'published_date', 'source']
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                for post in posts:
                    writer.writerow(post)
            logger.info(f"Saved CSV data to {csv_file}")

def main():
    """Main function."""
    scraper = RSSHubInstagramScraper(username="caffeborbone")
    scraper.run()

if __name__ == "__main__":
    main()
