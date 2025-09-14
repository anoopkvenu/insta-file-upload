import os
from dotenv import load_dotenv

# Load environment variables from .env file if present
load_dotenv()

AWS_ACCESS_KEY_ID = os.getenv('AWS_ACCESS_KEY_ID', 'local123')
AWS_SECRET_ACCESS_KEY = os.getenv('AWS_SECRET_ACCESS_KEY', 'local123')
REGION_NAME = os.getenv('REGION_NAME', 'us-east-1')
S3_BUCKET_NAME = os.getenv('S3_BUCKET_NAME', 'dev-insta-file-upload-bucket')
ENV = os.getenv('ENV', 'development')
IMAGE_TABLE_NAME = os.getenv('IMAGE_TABLE_NAME', 'InstaFileUploadImages')