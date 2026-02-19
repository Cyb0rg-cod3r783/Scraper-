"""
Run the full scraper with all 50 universities.

NOTE: This will take approximately 15-30 minutes to complete.
Each university requires:
- HTTP request (2-5 seconds)
- Potential Playwright fallback (10-30 seconds if needed)
- Data extraction and parsing (1-2 seconds)
- Database operations (1 second)

Total estimated time: 15-30 minutes for 50 universities
"""
import logging
from main import main

if __name__ == "__main__":
    print("=" * 60)
    print("FULL SCRAPER RUN - 50 UNIVERSITIES")
    print("=" * 60)
    print("This will take approximately 15-30 minutes.")
    print("Press Ctrl+C to cancel if needed.")
    print("=" * 60)
    print()
    
    main()
