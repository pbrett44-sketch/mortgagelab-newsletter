#!/usr/bin/env python3
"""
Main Newsletter Generation Script
Orchestrates the entire newsletter creation process
Now supports manual stories from Google Sheet
"""
import os
import sys
from datetime import datetime
import json

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from feed_aggregator import FeedAggregator
from ai_analyser import AIAnalyzer
from content_generator import ContentGenerator, sanitise_unicode
from christmas_theme import pick_formatter
from manual_stories import (
    load_manual_stories,
    format_manual_stories_for_prompt,
    insert_manual_section,
)
from recent_activity import load_recent_activity, format_recent_activity

def main():
    """Main newsletter generation pipeline"""
    print("="*70)
    print(" MORTGAGELAB.AI NEWSLETTER GENERATOR")
    print("="*70)
    print(f"\nStarted at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

    # Check for API key
    api_key = os.getenv('ANTHROPIC_API_KEY')
    if not api_key:
        print("ERROR: ANTHROPIC_API_KEY environment variable not set")
        print("Please set it with: export ANTHROPIC_API_KEY='your-api-key'")
        sys.exit(1)

    # Set up paths
    base_dir = os.path.dirname(os.path.abspath(__file__))
    feeds_config = os.path.join(base_dir, 'rss_feeds.json')
    output_dir = os.path.join(base_dir, 'output')

    # Create output directory if needed
    os.makedirs(output_dir, exist_ok=True)

    # Generate output filenames with date
    date_str = datetime.now().strftime('%Y-%m-%d')
    articles_raw_path = os.path.join(output_dir, f'articles_raw_{date_str}.json')
    articles_analyzed_path = os.path.join(output_dir, f'articles_analyzed_{date_str}.json')
    newsletter_content_path = os.path.join(output_dir, f'newsletter_content_{date_str}.txt')
    newsletter_html_path = os.path.join(output_dir, f'newsletter_{date_str}.html')

    try:
        # Step 1: Aggregate RSS Feeds
        print("\n" + "-"*70)
        print("STEP 1: Fetching RSS Feeds")
        print("-"*70)
        aggregator = FeedAggregator(feeds_config)
        articles = aggregator.fetch_all_feeds(days_back=7)
        aggregator.save_articles(articles_raw_path)

        # Record dead feeds so a moved URL cannot rot unnoticed. A single dead
        # feed must not kill the send, so this warns rather than exits, and the
        # workflow alerts on the file afterwards.
        feed_failures_path = os.path.join(output_dir, 'feed_failures.json')
        if aggregator.failed_feeds:
            with open(feed_failures_path, 'w', encoding='utf-8') as f:
                json.dump(aggregator.failed_feeds, f, indent=2, ensure_ascii=False)
            print(f"\nWARNING: {len(aggregator.failed_feeds)} feed(s) returned "
                  f"nothing. Details written to {feed_failures_path}")
        elif os.path.exists(feed_failures_path):
            os.remove(feed_failures_path)

        if len(articles) == 0:
            print("\nERROR: No articles found. Check RSS feeds.")
            sys.exit(1)

        # Step 2: AI Analysis and Ranking
        print("\n" + "-"*70)
        print("STEP 2: Analysing Articles with Claude AI")
        print("-"*70)
        analyzer = AIAnalyzer(api_key)
        analyzed_articles = analyzer.analyze_articles(articles)
        top_5 = analyzer.rank_articles(analyzed_articles, top_n=5)
        analyzer.save_analysis(analyzed_articles, articles_analyzed_path)

        # Step 3: Check for Manual Stories from Google Sheet
        print("\n" + "-"*70)
        print("STEP 3: Checking for Manual Stories")
        print("-"*70)
        manual_stories = load_manual_stories()
        recent_activity = load_recent_activity()

        # Step 4: Generate Newsletter Content
        print("\n" + "-"*70)
        print("STEP 4: Generating Newsletter Content")
        print("-"*70)
        generator = ContentGenerator(api_key)
        newsletter_content = generator.generate_newsletter(top_5)

        # Insert manual stories (if any) directly after the Top Stories and
        # before the Quiz and Weekend sections.
        if manual_stories:
            print(f"  Inserting {len(manual_stories)} manual story/stories "
                  f"before the Quiz/Weekend sections...")
            manual_section = format_manual_stories_for_prompt(manual_stories)
            # Sanitise manual stories content too
            manual_section = sanitise_unicode(manual_section)
            newsletter_content = insert_manual_section(
                newsletter_content, manual_section)

        # Recent Activity uses the same anchor (before Quiz/Weekend), and goes
        # in second so it lands after "Also This Week".
        if recent_activity:
            print(f"  Inserting {len(recent_activity)} Recent Activity item(s) "
                  f"before the Quiz/Weekend sections...")
            activity_section = sanitise_unicode(
                format_recent_activity(recent_activity))
            newsletter_content = insert_manual_section(
                newsletter_content, activity_section)

        generator.save_newsletter(newsletter_content, newsletter_content_path)

        # Step 5: Format as HTML
        print("\n" + "-"*70)
        print("STEP 5: Converting to HTML for Mailchimp")
        print("-"*70)
        formatter = pick_formatter()

        html = formatter.format_newsletter(
            newsletter_content,
            metadata={
                'date': datetime.now().strftime('%B %d, %Y')
            }
        )
        formatter.save_html(html, newsletter_html_path)

        # Success!
        print("\n" + "="*70)
        print(" SUCCESS!")
        print("="*70)
        print(f"\nNewsletter generated successfully at: {datetime.now().strftime('%H:%M:%S')}")
        if manual_stories:
            print(f"  Includes {len(manual_stories)} manual story/stories from Google Sheet")
        if recent_activity:
            print(f"  Includes {len(recent_activity)} Recent Activity item(s) from Google Sheet")
        print(f"\nOutput files:")
        print(f"  Raw articles: {articles_raw_path}")
        print(f"  Analysed articles: {articles_analyzed_path}")
        print(f"  Newsletter content: {newsletter_content_path}")
        print(f"  HTML newsletter: {newsletter_html_path}")
        print(f"\nReady for Mailchimp!")
        print("="*70)
        return 0

    except Exception as e:
        print(f"\nERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == '__main__':
    sys.exit(main())
