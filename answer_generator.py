#!/usr/bin/env python3
"""
Interview Answer Generator using Anthropic Claude API
Reads interview questions and generates professional answers
"""

import json
import logging
from datetime import datetime
import anthropic

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class InterviewAnswerGenerator:
    def __init__(self, api_key: str):
        """Initialize the answer generator with Anthropic API key"""
        self.client = anthropic.Anthropic(api_key=api_key)
        self.input_file = "glassdoor_interviews.json"
        self.output_file = "glassdoor_interviews_with_answers.json"

    def generate_answer(self, question: str, role: str, company: str) -> str:
        """Generate a professional answer for the interview question"""
        try:
            prompt = f"""You are a highly qualified {role} preparing for an interview at {company}.

Please provide a comprehensive, professional answer to this interview question:
"{question}"

Guidelines:
- Provide a structured, well-thought-out response
- Include specific examples or methodologies when relevant
- Keep the answer concise but thorough (2-4 paragraphs)
- Demonstrate technical knowledge and practical experience
- Show enthusiasm and cultural fit for the role
- If it's a technical question, provide step-by-step reasoning

Answer:"""

            message = self.client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=1000,
                temperature=0.7,
                messages=[{"role": "user", "content": prompt}]
            )

            return message.content[0].text.strip()

        except Exception as e:
            logger.error(f"Error generating answer for question: {str(e)}")
            return f"Error generating answer: {str(e)}"

    def process_interviews(self):
        """Process all interview questions and generate answers"""
        try:
            # Load existing interview data
            with open(self.input_file, 'r', encoding='utf-8') as f:
                interviews = json.load(f)

            logger.info(f"Loaded {len(interviews)} interviews")

            # Process each interview
            for i, interview in enumerate(interviews, 1):
                question = interview['question']
                role = interview['role']
                company = interview['company']

                logger.info(f"Processing {i}/{len(interviews)}: {company} - {role}")

                # Skip if answer already exists
                if 'answer' in interview and interview['answer']:
                    logger.info(f"Answer already exists for {company} question, skipping...")
                    continue

                # Generate answer
                answer = self.generate_answer(question, role, company)
                interview['answer'] = answer
                interview['answer_generated_at'] = datetime.now().isoformat()

                logger.info(f"Generated answer for {company} - {role}")

            # Save updated data
            with open(self.output_file, 'w', encoding='utf-8') as f:
                json.dump(interviews, f, indent=2, ensure_ascii=False)

            logger.info(f"Saved interviews with answers to {self.output_file}")
            return interviews

        except FileNotFoundError:
            logger.error(f"Input file {self.input_file} not found!")
            return []
        except json.JSONDecodeError:
            logger.error(f"Error reading JSON from {self.input_file}")
            return []
        except Exception as e:
            logger.error(f"Error processing interviews: {str(e)}")
            return []

    def generate_summary(self, interviews: list):
        """Generate a summary of the processed interviews"""
        if not interviews:
            return

        logger.info("\n" + "="*60)
        logger.info("INTERVIEW QUESTIONS AND ANSWERS SUMMARY")
        logger.info("="*60)

        for i, interview in enumerate(interviews, 1):
            logger.info(f"\n{i}. COMPANY: {interview['company']} ({interview.get('company_rating', 'N/A')})")
            logger.info(f"   ROLE: {interview['role']}")
            logger.info(f"   DATE: {interview.get('interview_date', 'Unknown')}")
            logger.info(f"   QUESTION: {interview['question'][:100]}{'...' if len(interview['question']) > 100 else ''}")

            if 'answer' in interview:
                answer_preview = interview['answer'][:150] + "..." if len(interview['answer']) > 150 else interview['answer']
                logger.info(f"   ANSWER: {answer_preview}")

            logger.info("-" * 60)

def main():
    """Main function to run the answer generator"""
    api_key = os.getenv('ANTHROPIC_API_KEY')

    if not api_key:
        logger.error("ANTHROPIC_API_KEY environment variable not set!")
        logger.error("Please set your Anthropic API key: export ANTHROPIC_API_KEY='your_api_key_here'")
        return

    generator = InterviewAnswerGenerator(api_key)

    logger.info("Starting interview answer generation...")
    interviews = generator.process_interviews()

    if interviews:
        generator.generate_summary(interviews)
        logger.info(f"\nProcess completed! Check {generator.output_file} for results.")
    else:
        logger.error("No interviews processed.")

if __name__ == "__main__":
    main()