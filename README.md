# Insta File Upload API

A FastAPI-based service for uploading, listing, and managing images using AWS S3 and DynamoDB (compatible with LocalStack for local development).

## Features
- Generate pre-signed S3 upload URLs for images
- Store and retrieve image metadata in DynamoDB
- List images 
- Download and delete images
- Unit and mocked tests for endpoints

## Requirements
- Python 3.8+
- FastAPI
- boto3
- python-dotenv
- LocalStack (for local AWS emulation, optional)

## Setup
1. **Clone the repository**
2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
3. **Configure environment variables:**
   Create a `.env` file in the project root:
   ```env
   AWS_ACCESS_KEY_ID=test
   AWS_SECRET_ACCESS_KEY=test
   REGION_NAME=us-east-1
   S3_BUCKET_NAME=your-bucket-name
   IMAGE_TABLE_NAME=your-table-name
   ```
4. **(Optional) Start LocalStack:**
   ```bash
   docker start localstack_main
   ```

## Running the API
```bash
uvicorn server:app --reload
```

## API Endpoints
### Generate Pre-signed Upload URL
- **POST** `/api/v1/get-presigned-url`
- Request body: `{ "userId": "string", "collectionName": "string" }`
- Response: `{ "imageId": "string", "uploadUrl": "string" }`

### List Images (with Pagination)
- **GET** `/api/v1/`
- Query params: `userId` (required), `collectionName` (optional), `limit`, `last_evaluated_key`
- Response: `{ "items": [...], "lastEvaluatedKey": ... }`

### Get Image Download URL
- **GET** `/api/v1/{userId}/{imageId}`
- Response: `{ "downloadUrl": "string" }`

### Delete Image
- **DELETE** `/api/v1/{userId}/{imageId}`
- Response: `{ "message": "Image deleted successfully" }`

## Testing
- Run all tests:
  ```bash
  pytest
  ```
- Mocked tests are in `tests/test_api_mocked.py` (no AWS required)

## Project Structure
- `api/v1/image.py` — Main API logic
- `services/` — S3 and DynamoDB service wrappers
- `config.py` — Configuration and environment loading
- `server.py` — FastAPI app entry point
- `tests/` — Unit and integration tests

## License
MIT
