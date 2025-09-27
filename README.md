# Interview Questions Scraper & Answer Generator

An automated system for scraping data science interview questions from Glassdoor and generating professional AI-powered answers.

## Features

- 🔍 **Glassdoor Scraper**: Automatically extracts recent interview questions from Tel Aviv data scientist positions
- 🤖 **AI Answer Generator**: Creates professional, tailored answers using Anthropic's Claude API
- ☁️ **Cloud Backup**: Automatically uploads results to Backblaze B2 cloud storage
- 📅 **Daily Automation**: Designed for daily collection with date-based file organization

## Components

### 1. Glassdoor Scraper (`glassdoor_scraper.py`)
- Scrapes interview questions from the past 2 days (today & yesterday)
- Uses Scrapfly API for reliable web scraping with anti-bot protection
- Extracts company info, roles, ratings, and interview dates
- Uses pattern matching for dynamic CSS classes

### 2. Answer Generator (`answer_generator.py`)
- Generates professional interview answers using Claude AI
- Tailors responses to specific companies and roles
- Handles technical questions with detailed explanations
- Supports multiple languages (detected from questions)

### 3. Backblaze Uploader (`backblaze_uploader.py`)
- Uploads interview data with answers to B2 cloud storage
- Uses current date as filename (YYYY-MM-DD.json)
- Provides upload summaries and file listings

## Setup

### Prerequisites
```bash
pip install scrapfly-sdk beautifulsoup4 anthropic b2sdk
```

### Environment Variables
Copy `.env.example` to `.env` and fill in your API keys:

```bash
cp .env.example .env
```

Required environment variables:
- `SCRAPFLY_API_KEY`: Your Scrapfly API key
- `ANTHROPIC_API_KEY`: Your Anthropic Claude API key
- `B2_KEY_ID`: Your Backblaze B2 Key ID
- `B2_APPLICATION_KEY`: Your Backblaze B2 Application Key
- `B2_BUCKET_NAME`: Your Backblaze B2 bucket name (optional, defaults to 'interview-questions')

### Configuration
Set environment variables:
```bash
export SCRAPFLY_API_KEY="your_scrapfly_api_key"
export ANTHROPIC_API_KEY="your_anthropic_api_key"
export B2_KEY_ID="your_b2_key_id"
export B2_APPLICATION_KEY="your_b2_application_key"
export B2_BUCKET_NAME="interview-questions"
```

## Usage

### Run Individual Components
```bash
# Scrape interview questions
python glassdoor_scraper.py

# Generate AI answers
python answer_generator.py

# Upload to cloud storage
python backblaze_uploader.py
```

### Full Pipeline
```bash
# Run all steps in sequence
python glassdoor_scraper.py && python answer_generator.py && python backblaze_uploader.py
```

## Output Files

- `glassdoor_interviews.json`: Raw scraped interview questions
- `glassdoor_interviews_with_answers.json`: Questions with AI-generated answers
- Cloud storage: `YYYY-MM-DD.json` files in Backblaze B2

## Sample Output

Each interview entry includes:
```json
{
  "question": "How would you reduce MDE other than reducing sample size?",
  "company": "Glovo",
  "role": "Product Data Scientist",
  "location": "Tel Aviv-Yafo",
  "company_rating": "3.4★",
  "interview_date": "Sep 27, 2025",
  "answer": "Let me address these questions about Minimum Detectable Effect...",
  "answer_generated_at": "2025-09-27T14:05:10.261486"
}
```

## Features Highlights

- **Smart Scraping**: Pattern matching handles dynamic CSS classes
- **Recent Focus**: Only captures interviews from past 2 days
- **Professional Answers**: AI generates company-specific, role-appropriate responses
- **Cloud Backup**: Automatic backup with organized date-based filenames
- **Comprehensive Data**: Includes company ratings, roles, and metadata

## Technical Details

- **Scrapfly Integration**: Handles JavaScript rendering and anti-bot protection
- **Claude AI Integration**: Uses latest Claude model for high-quality answers
- **B2 Cloud Storage**: Reliable backup with detailed upload confirmations
- **Error Handling**: Comprehensive logging and error recovery

## Future Enhancements

- Automated daily scheduling
- Email notifications for new interviews
- Multiple location support
- Advanced answer customization
- Web dashboard for viewing results

---

Built for data science interview preparation in Tel Aviv-Yafo market.