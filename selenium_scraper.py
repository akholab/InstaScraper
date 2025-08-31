#!/usr/bin/env python3
"""
Selenium-based Instagram Scraper
Uses browser automation to avoid anti-bot measures
"""

import time
import json
import logging
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any
import re
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('selenium_scraper.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class SeleniumInstagramScraper:
    def __init__(self, username: str = "caffeborbone", output_dir: str = "instagram_data"):
        self.username = username
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.driver = None
        
    def setup_driver(self):
        """Setup Chrome driver with anti-detection measures."""
        chrome_options = Options()
        
        # Anti-detection measures
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        # User agent
        chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
        
        # Window size
        chrome_options.add_argument("--window-size=1920,1080")
        
        # Disable images to speed up loading
        prefs = {"profile.managed_default_content_settings.images": 2}
        chrome_options.add_experimental_option("prefs", prefs)
        
        try:
            self.driver = webdriver.Chrome(options=chrome_options)
            # Remove webdriver property
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            logger.info("Chrome driver setup complete")
        except Exception as e:
            logger.error(f"Failed to setup Chrome driver: {e}")
            logger.info("Make sure you have Chrome and chromedriver installed")
            raise
    
    def scrape_profile(self) -> List[Dict[str, Any]]:
        """Scrape Instagram profile using Selenium."""
        if not self.driver:
            self.setup_driver()
        
        posts_data = []
        
        try:
            # Navigate to profile
            profile_url = f"https://www.instagram.com/{self.username}/"
            logger.info(f"Navigating to {profile_url}")
            
            self.driver.get(profile_url)
            time.sleep(5)  # Wait for page to load
            
            # Check if page loaded successfully
            if "Page Not Found" in self.driver.title or "Sorry, this page isn't available" in self.driver.page_source:
                logger.error("Profile not found or not accessible")
                return posts_data
            
            # Wait for posts to load
            try:
                WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "article"))
                )
            except TimeoutException:
                logger.warning("Posts didn't load within timeout")
            
            # Scroll to load more posts
            self.scroll_to_load_posts()
            
            # Extract posts
            posts_data = self.extract_posts_from_page()
            
        except Exception as e:
            logger.error(f"Error scraping profile: {e}")
        finally:
            if self.driver:
                self.driver.quit()
        
        return posts_data
    
    def scroll_to_load_posts(self, max_scrolls: int = 10):
        """Scroll down to load more posts."""
        logger.info("Scrolling to load more posts...")
        
        for i in range(max_scrolls):
            try:
                # Scroll down
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(2)
                
                # Check if we've loaded enough posts (last 2 years)
                posts = self.driver.find_elements(By.CSS_SELECTOR, "article a[href*='/p/']")
                if len(posts) > 100:  # Assuming we have enough posts
                    logger.info(f"Loaded {len(posts)} posts after {i+1} scrolls")
                    break
                    
            except Exception as e:
                logger.warning(f"Error during scroll {i+1}: {e}")
                break
    
    def extract_posts_from_page(self) -> List[Dict[str, Any]]:
        """Extract post data from the current page."""
        posts_data = []
        
        try:
            # Find all post links
            post_links = self.driver.find_elements(By.CSS_SELECTOR, "article a[href*='/p/']")
            logger.info(f"Found {len(post_links)} post links")
            
            # Extract data from each post
            for i, link in enumerate(post_links[:50]):  # Limit to first 50 posts
                try:
                    post_data = self.extract_post_data(link)
                    if post_data:
                        posts_data.append(post_data)
                        logger.info(f"Extracted post {i+1}/{len(post_links)}: {post_data.get('shortcode', 'unknown')}")
                    
                    # Small delay between posts
                    time.sleep(1)
                    
                except Exception as e:
                    logger.warning(f"Error extracting post {i+1}: {e}")
                    continue
                    
        except Exception as e:
            logger.error(f"Error extracting posts from page: {e}")
        
        return posts_data
    
    def extract_post_data(self, link_element) -> Dict[str, Any]:
        """Extract data from a single post link."""
        try:
            # Get post URL
            post_url = link_element.get_attribute('href')
            shortcode = post_url.split('/p/')[1].split('/')[0] if '/p/' in post_url else None
            
            # Get image URL
            img_element = link_element.find_element(By.CSS_SELECTOR, 'img')
            image_url = img_element.get_attribute('src') if img_element else None
            
            # Get alt text (might contain caption)
            alt_text = img_element.get_attribute('alt') if img_element else ""
            
            # Check if it's a video
            video_element = link_element.find_elements(By.CSS_SELECTOR, 'video')
            is_video = len(video_element) > 0
            
            return {
                "shortcode": shortcode,
                "url": post_url,
                "image_url": image_url,
                "alt_text": alt_text,
                "is_video": is_video,
                "source": "selenium"
            }
            
        except Exception as e:
            logger.warning(f"Error extracting post data: {e}")
            return None
    
    def scrape_individual_posts(self, post_urls: List[str]) -> List[Dict[str, Any]]:
        """Scrape individual post pages for more detailed data."""
        if not self.driver:
            self.setup_driver()
        
        detailed_posts = []
        
        for i, url in enumerate(post_urls[:20]):  # Limit to first 20 posts
            try:
                logger.info(f"Scraping detailed post {i+1}/{len(post_urls)}: {url}")
                
                self.driver.get(url)
                time.sleep(3)
                
                post_data = self.extract_detailed_post_data()
                if post_data:
                    detailed_posts.append(post_data)
                
                # Longer delay between detailed post scraping
                time.sleep(5)
                
            except Exception as e:
                logger.warning(f"Error scraping detailed post {url}: {e}")
                continue
        
        return detailed_posts
    
    def extract_detailed_post_data(self) -> Dict[str, Any]:
        """Extract detailed data from a single post page."""
        try:
            # Wait for post to load
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "article"))
            )
            
            # Extract caption
            caption = ""
            try:
                caption_element = self.driver.find_element(By.CSS_SELECTOR, "article div[data-testid='post-caption']")
                caption = caption_element.text
            except NoSuchElementException:
                pass
            
            # Extract likes count
            likes_count = 0
            try:
                likes_element = self.driver.find_element(By.CSS_SELECTOR, "section span[data-testid='like-count']")
                likes_text = likes_element.text
                likes_count = int(re.sub(r'[^\d]', '', likes_text)) if likes_text else 0
            except (NoSuchElementException, ValueError):
                pass
            
            # Extract comments count
            comments_count = 0
            try:
                comments_element = self.driver.find_element(By.CSS_SELECTOR, "section span[data-testid='comment-count']")
                comments_text = comments_element.text
                comments_count = int(re.sub(r'[^\d]', '', comments_text)) if comments_text else 0
            except (NoSuchElementException, ValueError):
                pass
            
            # Extract date
            date_text = ""
            try:
                time_element = self.driver.find_element(By.CSS_SELECTOR, "time")
                date_text = time_element.get_attribute('datetime')
            except NoSuchElementException:
                pass
            
            return {
                "caption": caption,
                "likes": likes_count,
                "comments": comments_count,
                "date": date_text,
                "url": self.driver.current_url
            }
            
        except Exception as e:
            logger.warning(f"Error extracting detailed post data: {e}")
            return None
    
    def run(self):
        """Run the Selenium scraper."""
        logger.info(f"Starting Selenium-based scraping for {self.username}")
        
        try:
            # Scrape profile overview
            posts_data = self.scrape_profile()
            
            if posts_data:
                # Get URLs for detailed scraping
                post_urls = [post['url'] for post in posts_data if post.get('url')]
                
                # Scrape detailed data for some posts
                detailed_posts = self.scrape_individual_posts(post_urls)
                
                # Combine data
                for i, post in enumerate(posts_data):
                    if i < len(detailed_posts) and detailed_posts[i]:
                        post.update(detailed_posts[i])
                
                # Save data
                self.save_data(posts_data)
                logger.info(f"Successfully scraped {len(posts_data)} posts")
            else:
                logger.warning("No posts were scraped")
                
        except Exception as e:
            logger.error(f"Error in Selenium scraper: {e}")
        finally:
            if self.driver:
                self.driver.quit()
    
    def save_data(self, posts: List[Dict[str, Any]]):
        """Save scraped data to files."""
        # Save as JSON
        json_file = self.output_dir / "selenium_posts.json"
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(posts, f, ensure_ascii=False, indent=2)
        logger.info(f"Saved {len(posts)} posts to {json_file}")
        
        # Save as CSV
        csv_file = self.output_dir / "selenium_posts.csv"
        if posts:
            import csv
            fieldnames = ['shortcode', 'url', 'image_url', 'alt_text', 'is_video', 'caption', 'likes', 'comments', 'date', 'source']
            with open(csv_file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                for post in posts:
                    writer.writerow(post)
            logger.info(f"Saved CSV data to {csv_file}")

def main():
    """Main function."""
    scraper = SeleniumInstagramScraper(username="caffeborbone")
    scraper.run()

if __name__ == "__main__":
    main()
