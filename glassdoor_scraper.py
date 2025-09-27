#!/usr/bin/env python3
"""
Glassdoor Interview Questions Scraper using Scrapfly SDK
Scrapes Tel Aviv data scientist interview questions daily
"""

import os
import json
from datetime import datetime
from scrapfly import ScrapeConfig, ScrapflyClient, ScrapeApiResponse
from bs4 import BeautifulSoup
import logging

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

class GlassdoorScraper:
    def __init__(self, api_key: str):
        """Initialize the scraper with Scrapfly API key"""
        self.client = ScrapflyClient(key=api_key)
        self.url = "https://www.glassdoor.com/Interview/tel-aviv-yafo-data-scientist-interview-questions-SRCH_IL.0,13_IM1002_KO14,28_SDRD.htm"
        self.output_file = "glassdoor_interviews.json"

    def scrape_interviews(self):
        """Scrape interview questions from Glassdoor"""
        logger.info(f"Starting scrape of Glassdoor at {datetime.now()}")

        try:
            # Configure scraping with anti-bot protection
            config = ScrapeConfig(
                url=self.url,
                render_js=True,  # Render JavaScript for dynamic content
                country="US",    # Use US proxy to avoid geo-blocking
                asp=True,        # Anti-scraping protection
                retry=True,      # Enable retry on failure
                headers={
                    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
                }
            )

            # Make the request
            response: ScrapeApiResponse = self.client.scrape(config)

            if response.success:
                logger.info("Successfully scraped the page")
                return self._parse_interviews(response.content)
            else:
                logger.error(f"Scraping failed: {response.error_message}")
                return []

        except Exception as e:
            logger.error(f"Error during scraping: {str(e)}")
            return []

    def _parse_interviews(self, html_content: str) -> list:
        """Parse interview questions from HTML content"""
        soup = BeautifulSoup(html_content, 'html.parser')
        interviews = []

        # Find interview question containers using pattern matching for dynamic class names
        # Look for divs with class containing "InterviewQuestion_interviewQuestionContainer"
        interview_containers = soup.find_all('div', class_=lambda x: x and 'InterviewQuestion_interviewQuestionContainer' in x)

        logger.info(f"Found {len(interview_containers)} interview containers")

        for container in interview_containers:
            try:
                # Extract the actual question text using pattern matching
                question_elem = container.find('p', class_=lambda x: x and 'InterviewQuestion_interviewQuestion' in x)
                if not question_elem:
                    continue

                question_text = question_elem.get_text(strip=True)

                # Skip if too short
                if len(question_text) < 10:
                    continue

                # Extract company information
                company_elem = container.find('p', {'data-test': 'company-name'})
                company = company_elem.get_text(strip=True).replace('Interviewed at ', '') if company_elem else "Unknown"

                # Extract role information
                role_elem = container.find('p', {'data-test': 'occupation'})
                role = role_elem.get_text(strip=True) if role_elem else "Data Scientist"

                # Extract rating using pattern matching
                rating_elem = container.find('span', class_=lambda x: x and 'rating-item_rating' in x)
                rating = rating_elem.get_text(strip=True) if rating_elem else "Unknown"

                # Extract timestamp using pattern matching
                timestamp_elem = container.find('span', class_=lambda x: x and 'timestamp_reviewDate' in x)
                interview_date = timestamp_elem.get_text(strip=True) if timestamp_elem else "Unknown"

                # Only include interviews posted today and yesterday
                from datetime import timedelta
                today = datetime.now()
                yesterday = today - timedelta(days=1)

                today_str = today.strftime("%b %d, %Y")  # Format: "Sep 27, 2025"
                yesterday_str = yesterday.strftime("%b %d, %Y")  # Format: "Sep 26, 2025"

                logger.debug(f"Comparing: '{interview_date}' vs today '{today_str}' or yesterday '{yesterday_str}' for {company}")
                if interview_date not in [today_str, yesterday_str]:
                    logger.debug(f"Skipping interview from {interview_date}, only taking today/yesterday ({today_str}/{yesterday_str})")
                    continue

                logger.info(f"Found recent interview: {company} - {role} ({interview_date})")

                interview_data = {
                    'question': question_text,
                    'company': company,
                    'role': role,
                    'location': 'Tel Aviv-Yafo',
                    'company_rating': rating,
                    'interview_date': interview_date,
                    'scraped_at': datetime.now().isoformat(),
                    'url': self.url
                }

                interviews.append(interview_data)

            except Exception as e:
                logger.warning(f"Error parsing interview container: {str(e)}")
                continue

        logger.info(f"Successfully parsed {len(interviews)} interviews")
        return interviews

    def save_data(self, interviews: list):
        """Save interview data to JSON file"""
        if not interviews:
            logger.warning("No interviews to save")
            return

        # Load existing data if file exists
        existing_data = []
        if os.path.exists(self.output_file):
            try:
                with open(self.output_file, 'r', encoding='utf-8') as f:
                    existing_data = json.load(f)
            except (json.JSONDecodeError, FileNotFoundError):
                logger.warning("Could not load existing data, starting fresh")
                existing_data = []

        # Combine new and existing data, avoiding duplicates
        existing_questions = {item['question'] for item in existing_data}
        new_interviews = [interview for interview in interviews
                         if interview['question'] not in existing_questions]

        if new_interviews:
            all_data = existing_data + new_interviews

            # Save updated data
            with open(self.output_file, 'w', encoding='utf-8') as f:
                json.dump(all_data, f, indent=2, ensure_ascii=False)

            logger.info(f"Saved {len(new_interviews)} new interviews. Total: {len(all_data)}")
        else:
            logger.info("No new interviews found")

    def run_scrape(self):
        """Run a single scraping session"""
        logger.info("Running daily Glassdoor scrape...")
        interviews = self.scrape_interviews()
        self.save_data(interviews)
        logger.info("Scraping seBssion completed")

def run_daily_scraper():
    """Main function to run the scraper once"""
    api_key = os.getenv('SCRAPFLY_API_KEY')

    if not api_key:
        logger.error("SCRAPFLY_API_KEY environment variable not set!")
        logger.error("Please set your Scrapfly API key: export SCRAPFLY_API_KEY='your_api_key_here'")
        return

    scraper = GlassdoorScraper(api_key)

    logger.info("Running scrape...")
    scraper.run_scrape()

if __name__ == "__main__":
    run_daily_scraper()