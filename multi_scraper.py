#!/usr/bin/env python3
"""
Multi-Approach Instagram Scraper
Tries multiple scraping methods to maximize success rate
"""

import time
import json
import logging
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('multi_scraper.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def try_instaloader(username: str, output_dir: str) -> List[Dict[str, Any]]:
    """Try the original Instaloader approach."""
    logger.info("=" * 50)
    logger.info("METHOD 1: Instaloader")
    logger.info("=" * 50)
    
    try:
        from instagram_scraper import InstagramScraper
        scraper = InstagramScraper(username=username, output_dir=output_dir)
        scraper.run()
        
        # Check if data was created
        json_file = Path(output_dir) / "instagram_posts.json"
        if json_file.exists():
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            logger.info(f"Instaloader method: {len(data)} posts scraped")
            return data
        else:
            logger.warning("Instaloader method: No data file created")
            return []
            
    except Exception as e:
        logger.error(f"Instaloader method failed: {e}")
        return []

def try_rsshub(username: str, output_dir: str) -> List[Dict[str, Any]]:
    """Try the RSSHub approach."""
    logger.info("=" * 50)
    logger.info("METHOD 2: RSSHub")
    logger.info("=" * 50)
    
    try:
        from rsshub_scraper import RSSHubInstagramScraper
        scraper = RSSHubInstagramScraper(username=username, output_dir=output_dir)
        scraper.run()
        
        # Check if data was created
        json_file = Path(output_dir) / "rsshub_posts.json"
        if json_file.exists():
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            logger.info(f"RSSHub method: {len(data)} posts scraped")
            return data
        else:
            logger.warning("RSSHub method: No data file created")
            return []
            
    except Exception as e:
        logger.error(f"RSSHub method failed: {e}")
        return []

def try_selenium(username: str, output_dir: str) -> List[Dict[str, Any]]:
    """Try the Selenium approach."""
    logger.info("=" * 50)
    logger.info("METHOD 3: Selenium")
    logger.info("=" * 50)
    
    try:
        from selenium_scraper import SeleniumInstagramScraper
        scraper = SeleniumInstagramScraper(username=username, output_dir=output_dir)
        scraper.run()
        
        # Check if data was created
        json_file = Path(output_dir) / "selenium_posts.json"
        if json_file.exists():
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            logger.info(f"Selenium method: {len(data)} posts scraped")
            return data
        else:
            logger.warning("Selenium method: No data file created")
            return []
            
    except Exception as e:
        logger.error(f"Selenium method failed: {e}")
        return []

def combine_results(all_results: List[List[Dict[str, Any]]], output_dir: str):
    """Combine results from all methods and remove duplicates."""
    logger.info("=" * 50)
    logger.info("COMBINING RESULTS")
    logger.info("=" * 50)
    
    # Flatten all results
    all_posts = []
    for result in all_results:
        all_posts.extend(result)
    
    # Remove duplicates based on shortcode
    unique_posts = {}
    for post in all_posts:
        shortcode = post.get('shortcode')
        if shortcode and shortcode not in unique_posts:
            unique_posts[shortcode] = post
        elif not shortcode:
            # For posts without shortcode, use URL
            url = post.get('url') or post.get('link')
            if url and url not in unique_posts:
                unique_posts[url] = post
    
    combined_posts = list(unique_posts.values())
    
    # Save combined results
    json_file = Path(output_dir) / "combined_posts.json"
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(combined_posts, f, ensure_ascii=False, indent=2)
    
    # Save summary
    summary = {
        "total_unique_posts": len(combined_posts),
        "scraping_date": datetime.now().isoformat(),
        "methods_used": [],
        "post_sources": {}
    }
    
    for i, result in enumerate(all_results):
        if result:
            method_name = ["Instaloader", "RSSHub", "Selenium"][i]
            summary["methods_used"].append(method_name)
            summary["post_sources"][method_name] = len(result)
    
    summary_file = Path(output_dir) / "scraping_summary.json"
    with open(summary_file, 'w', encoding='utf-8') as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    
    logger.info(f"Combined results: {len(combined_posts)} unique posts")
    logger.info(f"Summary saved to: {summary_file}")
    logger.info(f"Combined data saved to: {json_file}")
    
    return combined_posts

def main():
    """Main function to run all scraping methods."""
    username = "caffeborbone"
    output_dir = "instagram_data"
    
    print("Instagram Multi-Method Scraper")
    print("=" * 50)
    print(f"Target: @{username}")
    print("This script will try multiple scraping approaches:")
    print("1. Instaloader (original method)")
    print("2. RSSHub (third-party feeds)")
    print("3. Selenium (browser automation)")
    print()
    
    # Create output directory
    Path(output_dir).mkdir(exist_ok=True)
    
    all_results = []
    
    # Try each method
    methods = [
        ("Instaloader", try_instaloader),
        ("RSSHub", try_rsshub),
        ("Selenium", try_selenium)
    ]
    
    for method_name, method_func in methods:
        print(f"\nTrying {method_name} method...")
        try:
            result = method_func(username, output_dir)
            all_results.append(result)
            
            if result:
                print(f"✅ {method_name}: {len(result)} posts found")
            else:
                print(f"❌ {method_name}: No posts found")
                
        except Exception as e:
            print(f"❌ {method_name}: Failed - {e}")
            all_results.append([])
        
        # Wait between methods
        if method_name != "Selenium":  # Don't wait after the last method
            print("Waiting 10 seconds before next method...")
            time.sleep(10)
    
    # Combine results
    print("\n" + "=" * 50)
    print("COMBINING RESULTS")
    print("=" * 50)
    
    combined_posts = combine_results(all_results, output_dir)
    
    # Final summary
    print("\n" + "=" * 50)
    print("FINAL SUMMARY")
    print("=" * 50)
    print(f"Total unique posts scraped: {len(combined_posts)}")
    
    successful_methods = [methods[i][0] for i, result in enumerate(all_results) if result]
    if successful_methods:
        print(f"Successful methods: {', '.join(successful_methods)}")
    else:
        print("❌ No methods were successful")
        print("\nSuggestions:")
        print("- Try running during off-peak hours")
        print("- Use a VPN to change your IP")
        print("- Wait a few hours and try again")
        print("- Consider using a different network")
    
    print(f"\nData saved to: {output_dir}/")
    print("Files created:")
    print("- combined_posts.json (all unique posts)")
    print("- scraping_summary.json (method summary)")
    print("- Individual method files (if successful)")

if __name__ == "__main__":
    main()
