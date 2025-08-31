#!/usr/bin/env python3
"""
Data Analysis Script for Instagram Scraper Results
Analyzes the scraped data from the Instagram scraper and provides insights.
"""

import json
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
from datetime import datetime
import re
from collections import Counter
import numpy as np

class InstagramDataAnalyzer:
    def __init__(self, data_dir: str = "instagram_data"):
        self.data_dir = Path(data_dir)
        self.posts_data = None
        self.df = None
        
    def load_data(self):
        """Load the scraped Instagram data."""
        json_file = self.data_dir / "instagram_posts.json"
        
        if not json_file.exists():
            print(f"Error: {json_file} not found. Please run the scraper first.")
            return False
            
        try:
            with open(json_file, 'r', encoding='utf-8') as f:
                self.posts_data = json.load(f)
            
            # Convert to DataFrame
            self.df = pd.DataFrame(self.posts_data)
            
            # Convert date columns
            if 'taken_at_utc' in self.df.columns:
                self.df['taken_at_utc'] = pd.to_datetime(self.df['taken_at_utc'])
            
            print(f"Loaded {len(self.df)} posts from {json_file}")
            return True
            
        except Exception as e:
            print(f"Error loading data: {e}")
            return False
    
    def basic_statistics(self):
        """Display basic statistics about the scraped data."""
        if self.df is None:
            print("No data loaded. Call load_data() first.")
            return
        
        print("\n" + "="*50)
        print("BASIC STATISTICS")
        print("="*50)
        
        # Overall statistics
        print(f"Total Posts: {len(self.df)}")
        print(f"Date Range: {self.df['taken_at_utc'].min()} to {self.df['taken_at_utc'].max()}")
        print(f"Total Likes: {self.df['likes'].sum():,}")
        print(f"Total Comments: {self.df['comments'].sum():,}")
        print(f"Average Likes per Post: {self.df['likes'].mean():.1f}")
        print(f"Average Comments per Post: {self.df['comments'].mean():.1f}")
        
        # Media type breakdown
        video_count = self.df['is_video'].sum()
        photo_count = len(self.df) - video_count
        sidecar_count = self.df['is_sidecar'].sum()
        
        print(f"\nMedia Types:")
        print(f"  Photos: {photo_count} ({photo_count/len(self.df)*100:.1f}%)")
        print(f"  Videos: {video_count} ({video_count/len(self.df)*100:.1f}%)")
        print(f"  Sidecar Posts: {sidecar_count} ({sidecar_count/len(self.df)*100:.1f}%)")
        
        # Posts with location
        location_count = self.df['location'].notna().sum()
        print(f"Posts with Location: {location_count} ({location_count/len(self.df)*100:.1f}%)")
    
    def engagement_analysis(self):
        """Analyze engagement patterns."""
        if self.df is None:
            print("No data loaded. Call load_data() first.")
            return
        
        print("\n" + "="*50)
        print("ENGAGEMENT ANALYSIS")
        print("="*50)
        
        # Top performing posts
        print("\nTop 10 Posts by Likes:")
        top_likes = self.df.nlargest(10, 'likes')[['shortcode', 'likes', 'comments', 'taken_at_utc', 'caption']]
        for _, row in top_likes.iterrows():
            caption_preview = row['caption'][:50] + "..." if len(row['caption']) > 50 else row['caption']
            print(f"  {row['shortcode']}: {row['likes']:,} likes, {row['comments']} comments - {caption_preview}")
        
        print("\nTop 10 Posts by Comments:")
        top_comments = self.df.nlargest(10, 'comments')[['shortcode', 'likes', 'comments', 'taken_at_utc', 'caption']]
        for _, row in top_comments.iterrows():
            caption_preview = row['caption'][:50] + "..." if len(row['caption']) > 50 else row['caption']
            print(f"  {row['shortcode']}: {row['comments']} comments, {row['likes']:,} likes - {caption_preview}")
        
        # Engagement by media type
        print("\nEngagement by Media Type:")
        engagement_by_type = self.df.groupby('is_video').agg({
            'likes': ['mean', 'median'],
            'comments': ['mean', 'median']
        }).round(1)
        print(engagement_by_type)
    
    def hashtag_analysis(self):
        """Analyze hashtag usage patterns."""
        if self.df is None:
            print("No data loaded. Call load_data() first.")
            return
        
        print("\n" + "="*50)
        print("HASHTAG ANALYSIS")
        print("="*50)
        
        # Collect all hashtags
        all_hashtags = []
        for hashtags in self.df['hashtags']:
            if hashtags:
                all_hashtags.extend(hashtags)
        
        if not all_hashtags:
            print("No hashtags found in the data.")
            return
        
        # Count hashtag frequency
        hashtag_counts = Counter(all_hashtags)
        
        print(f"Total hashtags used: {len(all_hashtags)}")
        print(f"Unique hashtags: {len(hashtag_counts)}")
        print(f"Average hashtags per post: {len(all_hashtags) / len(self.df):.1f}")
        
        print("\nTop 20 Most Used Hashtags:")
        for hashtag, count in hashtag_counts.most_common(20):
            print(f"  #{hashtag}: {count} times")
        
        # Hashtags with highest engagement
        hashtag_engagement = {}
        for _, row in self.df.iterrows():
            if row['hashtags']:
                engagement = row['likes'] + row['comments']
                for hashtag in row['hashtags']:
                    if hashtag not in hashtag_engagement:
                        hashtag_engagement[hashtag] = {'total_engagement': 0, 'posts': 0}
                    hashtag_engagement[hashtag]['total_engagement'] += engagement
                    hashtag_engagement[hashtag]['posts'] += 1
        
        # Calculate average engagement per hashtag
        avg_engagement = {}
        for hashtag, data in hashtag_engagement.items():
            avg_engagement[hashtag] = data['total_engagement'] / data['posts']
        
        print("\nTop 10 Hashtags by Average Engagement:")
        sorted_hashtags = sorted(avg_engagement.items(), key=lambda x: x[1], reverse=True)
        for hashtag, avg_eng in sorted_hashtags[:10]:
            posts_count = hashtag_engagement[hashtag]['posts']
            print(f"  #{hashtag}: {avg_eng:.1f} avg engagement ({posts_count} posts)")
    
    def temporal_analysis(self):
        """Analyze posting patterns over time."""
        if self.df is None:
            print("No data loaded. Call load_data() first.")
            return
        
        print("\n" + "="*50)
        print("TEMPORAL ANALYSIS")
        print("="*50)
        
        # Posts per month
        self.df['month'] = self.df['taken_at_utc'].dt.to_period('M')
        monthly_posts = self.df.groupby('month').size()
        
        print("\nPosts per Month:")
        for month, count in monthly_posts.items():
            print(f"  {month}: {count} posts")
        
        # Average engagement by month
        monthly_engagement = self.df.groupby('month').agg({
            'likes': 'mean',
            'comments': 'mean'
        }).round(1)
        
        print("\nAverage Engagement by Month:")
        print(monthly_engagement)
        
        # Day of week analysis
        self.df['day_of_week'] = self.df['taken_at_utc'].dt.day_name()
        dow_posts = self.df.groupby('day_of_week').size()
        
        print("\nPosts by Day of Week:")
        for day, count in dow_posts.items():
            print(f"  {day}: {count} posts")
        
        # Hour of day analysis
        self.df['hour'] = self.df['taken_at_utc'].dt.hour
        hourly_posts = self.df.groupby('hour').size()
        
        print("\nPosts by Hour of Day:")
        for hour, count in hourly_posts.items():
            print(f"  {hour:02d}:00: {count} posts")
    
    def caption_analysis(self):
        """Analyze caption content and patterns."""
        if self.df is None:
            print("No data loaded. Call load_data() first.")
            return
        
        print("\n" + "="*50)
        print("CAPTION ANALYSIS")
        print("="*50)
        
        # Caption length analysis
        self.df['caption_length'] = self.df['caption'].str.len()
        
        print(f"Average caption length: {self.df['caption_length'].mean():.1f} characters")
        print(f"Median caption length: {self.df['caption_length'].median():.1f} characters")
        print(f"Shortest caption: {self.df['caption_length'].min()} characters")
        print(f"Longest caption: {self.df['caption_length'].max()} characters")
        
        # Posts without captions
        no_caption_count = (self.df['caption'] == '').sum()
        print(f"Posts without captions: {no_caption_count} ({no_caption_count/len(self.df)*100:.1f}%)")
        
        # Caption length vs engagement
        correlation_likes = self.df['caption_length'].corr(self.df['likes'])
        correlation_comments = self.df['caption_length'].corr(self.df['comments'])
        
        print(f"\nCorrelation between caption length and:")
        print(f"  Likes: {correlation_likes:.3f}")
        print(f"  Comments: {correlation_comments:.3f}")
        
        # Most common words in captions
        all_captions = ' '.join(self.df['caption'].dropna()).lower()
        words = re.findall(r'\b\w+\b', all_captions)
        word_counts = Counter(words)
        
        # Remove common stop words
        stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might', 'must', 'can', 'this', 'that', 'these', 'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they', 'me', 'him', 'her', 'us', 'them', 'my', 'your', 'his', 'her', 'its', 'our', 'their', 'mine', 'yours', 'his', 'hers', 'ours', 'theirs'}
        filtered_words = {word: count for word, count in word_counts.items() if word not in stop_words and len(word) > 2}
        
        print("\nTop 20 Most Common Words in Captions:")
        for word, count in Counter(filtered_words).most_common(20):
            print(f"  '{word}': {count} times")
    
    def generate_plots(self, save_plots: bool = True):
        """Generate visualizations of the data."""
        if self.df is None:
            print("No data loaded. Call load_data() first.")
            return
        
        print("\n" + "="*50)
        print("GENERATING PLOTS")
        print("="*50)
        
        # Set up the plotting style
        plt.style.use('default')
        sns.set_palette("husl")
        
        # Create figure with subplots
        fig, axes = plt.subplots(2, 3, figsize=(18, 12))
        fig.suptitle('Instagram Data Analysis - Caffe Borbone', fontsize=16, fontweight='bold')
        
        # 1. Posts over time
        monthly_posts = self.df.groupby(self.df['taken_at_utc'].dt.to_period('M')).size()
        axes[0, 0].plot(range(len(monthly_posts)), monthly_posts.values, marker='o')
        axes[0, 0].set_title('Posts per Month')
        axes[0, 0].set_xlabel('Month')
        axes[0, 0].set_ylabel('Number of Posts')
        axes[0, 0].tick_params(axis='x', rotation=45)
        
        # 2. Engagement over time
        monthly_engagement = self.df.groupby(self.df['taken_at_utc'].dt.to_period('M')).agg({
            'likes': 'mean',
            'comments': 'mean'
        })
        axes[0, 1].plot(range(len(monthly_engagement)), monthly_engagement['likes'], label='Likes', marker='o')
        axes[0, 1].plot(range(len(monthly_engagement)), monthly_engagement['comments'], label='Comments', marker='s')
        axes[0, 1].set_title('Average Engagement per Month')
        axes[0, 1].set_xlabel('Month')
        axes[0, 1].set_ylabel('Average Engagement')
        axes[0, 1].legend()
        axes[0, 1].tick_params(axis='x', rotation=45)
        
        # 3. Media type distribution
        media_types = ['Photos', 'Videos']
        media_counts = [len(self.df) - self.df['is_video'].sum(), self.df['is_video'].sum()]
        axes[0, 2].pie(media_counts, labels=media_types, autopct='%1.1f%%', startangle=90)
        axes[0, 2].set_title('Media Type Distribution')
        
        # 4. Engagement distribution
        axes[1, 0].hist(self.df['likes'], bins=30, alpha=0.7, edgecolor='black')
        axes[1, 0].set_title('Distribution of Likes')
        axes[1, 0].set_xlabel('Likes')
        axes[1, 0].set_ylabel('Frequency')
        
        # 5. Caption length vs engagement
        axes[1, 1].scatter(self.df['caption_length'], self.df['likes'], alpha=0.6)
        axes[1, 1].set_title('Caption Length vs Likes')
        axes[1, 1].set_xlabel('Caption Length (characters)')
        axes[1, 1].set_ylabel('Likes')
        
        # 6. Day of week posting pattern
        dow_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        dow_posts = self.df.groupby('day_of_week').size().reindex(dow_order)
        axes[1, 2].bar(range(len(dow_posts)), dow_posts.values)
        axes[1, 2].set_title('Posts by Day of Week')
        axes[1, 2].set_xlabel('Day of Week')
        axes[1, 2].set_ylabel('Number of Posts')
        axes[1, 2].set_xticks(range(len(dow_posts)))
        axes[1, 2].set_xticklabels(dow_posts.index, rotation=45)
        
        plt.tight_layout()
        
        if save_plots:
            plot_file = self.data_dir / "instagram_analysis_plots.png"
            plt.savefig(plot_file, dpi=300, bbox_inches='tight')
            print(f"Plots saved to: {plot_file}")
        
        plt.show()
    
    def export_analysis_report(self):
        """Export a comprehensive analysis report."""
        if self.df is None:
            print("No data loaded. Call load_data() first.")
            return
        
        report_file = self.data_dir / "analysis_report.txt"
        
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write("INSTAGRAM DATA ANALYSIS REPORT\n")
            f.write("=" * 50 + "\n\n")
            f.write(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Data source: {self.data_dir}/instagram_posts.json\n\n")
            
            # Basic statistics
            f.write("BASIC STATISTICS\n")
            f.write("-" * 20 + "\n")
            f.write(f"Total Posts: {len(self.df)}\n")
            f.write(f"Date Range: {self.df['taken_at_utc'].min()} to {self.df['taken_at_utc'].max()}\n")
            f.write(f"Total Likes: {self.df['likes'].sum():,}\n")
            f.write(f"Total Comments: {self.df['comments'].sum():,}\n")
            f.write(f"Average Likes per Post: {self.df['likes'].mean():.1f}\n")
            f.write(f"Average Comments per Post: {self.df['comments'].mean():.1f}\n\n")
            
            # Top performing posts
            f.write("TOP PERFORMING POSTS\n")
            f.write("-" * 20 + "\n")
            top_likes = self.df.nlargest(5, 'likes')[['shortcode', 'likes', 'comments', 'taken_at_utc']]
            f.write("Top 5 Posts by Likes:\n")
            for _, row in top_likes.iterrows():
                f.write(f"  {row['shortcode']}: {row['likes']:,} likes, {row['comments']} comments ({row['taken_at_utc'].strftime('%Y-%m-%d')})\n")
            f.write("\n")
            
            # Hashtag analysis
            all_hashtags = []
            for hashtags in self.df['hashtags']:
                if hashtags:
                    all_hashtags.extend(hashtags)
            
            if all_hashtags:
                hashtag_counts = Counter(all_hashtags)
                f.write("TOP HASHTAGS\n")
                f.write("-" * 20 + "\n")
                f.write(f"Total hashtags used: {len(all_hashtags)}\n")
                f.write(f"Unique hashtags: {len(hashtag_counts)}\n")
                f.write("Top 10 hashtags:\n")
                for hashtag, count in hashtag_counts.most_common(10):
                    f.write(f"  #{hashtag}: {count} times\n")
                f.write("\n")
        
        print(f"Analysis report exported to: {report_file}")

def main():
    """Main function to run the analysis."""
    analyzer = InstagramDataAnalyzer()
    
    if not analyzer.load_data():
        return
    
    # Run all analyses
    analyzer.basic_statistics()
    analyzer.engagement_analysis()
    analyzer.hashtag_analysis()
    analyzer.temporal_analysis()
    analyzer.caption_analysis()
    
    # Generate visualizations
    try:
        analyzer.generate_plots()
    except Exception as e:
        print(f"Could not generate plots: {e}")
        print("Make sure matplotlib and seaborn are installed: pip install matplotlib seaborn")
    
    # Export report
    analyzer.export_analysis_report()
    
    print("\nAnalysis complete! Check the generated files in the instagram_data directory.")

if __name__ == "__main__":
    main()
