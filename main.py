#!/usr/bin/env python
"""
Ontario Education Scraper - Main Entry Point
Task 13: CLI implementation
"""
import sys
import argparse
from src.config_manager import ConfigurationManager
from src.pipeline import DataPipeline


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='Ontario Education Scraper - Scrape university and college data'
    )
    
    parser.add_argument(
        '--config',
        default='config/institutions.json',
        help='Path to institutions configuration file (default: config/institutions.json)'
    )
    
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Run without writing to database (not implemented yet)'
    )
    
    args = parser.parse_args()
    
    try:
        # Initialize configuration
        print("=" * 60)
        print("Ontario Education Scraper")
        print("=" * 60)
        print(f"\nLoading configuration from: {args.config}")
        
        config = ConfigurationManager(config_file_path=args.config)
        
        # Verify configuration
        print(f"✅ Firecrawl API key: {'configured' if config.get_firecrawl_api_key() else 'missing'}")
        print(f"✅ Supabase URL: {'configured' if config.get_supabase_url() else 'missing'}")
        print(f"✅ OpenAI API key: {'configured' if config.get_openai_api_key() else 'not configured (optional)'}")
        
        institutions = config.load_institutions_config()
        print(f"✅ Loaded {len(institutions)} institutions")
        
        if args.dry_run:
            print("\n⚠️  DRY RUN MODE - No data will be written to database")
            print("\nInstitutions to scrape:")
            for inst in institutions:
                print(f"  • {inst['name']} - {inst['url']}")
            return 0
        
        # Run pipeline
        print("\n" + "=" * 60)
        print("Starting scraping pipeline...")
        print("=" * 60 + "\n")
        
        pipeline = DataPipeline(config)
        stats = pipeline.run()
        
        # Print summary
        print("\n" + "=" * 60)
        print("SCRAPING COMPLETE")
        print("=" * 60)
        print(f"Institutions processed: {stats['institutions_processed']}")
        print(f"Programs extracted: {stats['programs_extracted']}")
        print(f"Records stored: {stats['records_stored']}")
        print(f"Errors encountered: {len(stats['errors'])}")
        
        if stats['errors']:
            print("\nErrors:")
            for error in stats['errors']:
                print(f"  • {error['institution']}: {error['error']}")
        
        print("\n✅ Check your Supabase dashboard to see the data!")
        
        return 0
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Scraping interrupted by user")
        return 1
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
