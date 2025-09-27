#!/usr/bin/env python3
"""
Backblaze B2 Uploader for Interview Data
Uploads interview questions with AI-generated answers to B2 cloud storage
"""

import json
import logging
from datetime import datetime
import os
from b2sdk.v2 import InMemoryAccountInfo, B2Api, UploadSourceBytes

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class BackblazeUploader:
    def __init__(self, key_id: str, application_key: str, bucket_name: str):
        """Initialize Backblaze B2 uploader"""
        self.key_id = key_id
        self.application_key = application_key
        self.bucket_name = bucket_name
        self.input_file = "glassdoor_interviews_with_answers.json"

        # Initialize B2 API
        self.info = InMemoryAccountInfo()
        self.b2_api = B2Api(self.info)

    def authenticate(self):
        """Authenticate with Backblaze B2"""
        try:
            self.b2_api.authorize_account("production", self.key_id, self.application_key)
            logger.info("Successfully authenticated with Backblaze B2")
            return True
        except Exception as e:
            logger.error(f"Authentication failed: {str(e)}")
            return False

    def get_bucket(self):
        """Get the target bucket"""
        try:
            bucket = self.b2_api.get_bucket_by_name(self.bucket_name)
            logger.info(f"Found bucket: {self.bucket_name}")
            return bucket
        except Exception as e:
            logger.error(f"Error accessing bucket {self.bucket_name}: {str(e)}")
            return None

    def upload_file(self):
        """Upload interview data to Backblaze B2"""
        try:
            # Check if input file exists
            if not os.path.exists(self.input_file):
                logger.error(f"Input file {self.input_file} not found!")
                return False

            # Authenticate
            if not self.authenticate():
                return False

            # Get bucket
            bucket = self.get_bucket()
            if not bucket:
                return False

            # Read the file
            with open(self.input_file, 'r', encoding='utf-8') as f:
                file_content = f.read()

            # Generate filename with current date
            current_date = datetime.now().strftime("%Y-%m-%d")
            filename = f"{current_date}.json"

            # Upload to B2
            logger.info(f"Uploading {self.input_file} as {filename}...")

            upload_source = UploadSourceBytes(file_content.encode('utf-8'))
            file_info = bucket.upload(
                upload_source,
                filename,
                content_type='application/json'
            )

            logger.info(f"Successfully uploaded file!")
            logger.info(f"File ID: {file_info.id_}")
            logger.info(f"File Name: {file_info.file_name}")
            logger.info(f"File Size: {file_info.size} bytes")
            logger.info(f"Upload Timestamp: {datetime.fromtimestamp(file_info.upload_timestamp / 1000)}")

            return True

        except Exception as e:
            logger.error(f"Upload failed: {str(e)}")
            return False

    def list_recent_files(self, limit=5):
        """List recent files in the bucket"""
        try:
            if not self.authenticate():
                return []

            bucket = self.get_bucket()
            if not bucket:
                return []

            logger.info(f"\nRecent files in bucket '{self.bucket_name}':")
            logger.info("-" * 60)

            files = []
            count = 0
            for file_info, _ in bucket.ls():
                if count >= limit:
                    break
                upload_time = datetime.fromtimestamp(file_info.upload_timestamp / 1000)
                logger.info(f"File: {file_info.file_name}")
                logger.info(f"  Size: {file_info.size} bytes")
                logger.info(f"  Uploaded: {upload_time}")
                logger.info(f"  File ID: {file_info.id_}")
                logger.info("-" * 60)
                files.append({
                    'name': file_info.file_name,
                    'size': file_info.size,
                    'uploaded': upload_time.isoformat(),
                    'file_id': file_info.id_
                })
                count += 1

            return files

        except Exception as e:
            logger.error(f"Error listing files: {str(e)}")
            return []

    def upload_with_summary(self):
        """Upload file and show summary"""
        logger.info("Starting upload to Backblaze B2...")

        # Load and display summary of what we're uploading
        try:
            with open(self.input_file, 'r', encoding='utf-8') as f:
                data = json.load(f)

            logger.info(f"\n📊 Upload Summary:")
            logger.info(f"📁 File: {self.input_file}")
            logger.info(f"📈 Total interviews: {len(data)}")
            logger.info(f"🏢 Companies: {len(set(item['company'] for item in data))}")
            logger.info(f"🎯 Bucket: {self.bucket_name}")

            # Show companies
            companies = [item['company'] for item in data]
            logger.info(f"🏢 Companies included: {', '.join(companies[:5])}{'...' if len(companies) > 5 else ''}")

        except Exception as e:
            logger.warning(f"Could not read file summary: {str(e)}")

        # Upload
        success = self.upload_file()

        if success:
            logger.info("\n✅ Upload completed successfully!")
            logger.info("📂 Listing recent files in bucket:")
            self.list_recent_files(3)
        else:
            logger.error("\n❌ Upload failed!")

        return success

def main():
    """Main function to upload interview data"""
    # Backblaze B2 credentials from environment variables
    KEY_ID = os.getenv('B2_KEY_ID')
    APPLICATION_KEY = os.getenv('B2_APPLICATION_KEY')
    BUCKET_NAME = os.getenv('B2_BUCKET_NAME', 'interview-questions')

    if not KEY_ID or not APPLICATION_KEY:
        logger.error("Backblaze B2 credentials not set!")
        logger.error("Please set environment variables:")
        logger.error("export B2_KEY_ID='your_key_id'")
        logger.error("export B2_APPLICATION_KEY='your_application_key'")
        logger.error("export B2_BUCKET_NAME='your_bucket_name'  # optional, defaults to 'interview-questions'")
        return

    uploader = BackblazeUploader(KEY_ID, APPLICATION_KEY, BUCKET_NAME)
    uploader.upload_with_summary()

if __name__ == "__main__":
    main()