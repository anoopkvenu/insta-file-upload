from fastapi import APIRouter
from botocore.exceptions import ClientError
from fastapi import HTTPException
from config import REGION_NAME, S3_BUCKET_NAME, AWS_SECRET_ACCESS_KEY, AWS_ACCESS_KEY_ID, IMAGE_TABLE_NAME
from pydantic import BaseModel
from typing import List, Optional
from services.s3_service import S3UploadService
from services.dynamo_db_servcie import DynamoDBService
from boto3.dynamodb.conditions import Attr, Key
import uuid
import datetime
import traceback

router = APIRouter()

class PreSignedRequest(BaseModel):
    userId: str
    collectionName: Optional[str] = "default"
    

def get_s3_client():
    return S3UploadService(
        bucket_name=S3_BUCKET_NAME,region=REGION_NAME,
        access_key=AWS_ACCESS_KEY_ID,secret_key=AWS_SECRET_ACCESS_KEY)

def get_dynamo_client():
    return DynamoDBService(
        table_name=IMAGE_TABLE_NAME,region=REGION_NAME,
        access_key=AWS_ACCESS_KEY_ID,secret_key=AWS_SECRET_ACCESS_KEY)

dynamo_client = get_dynamo_client()
s3_client = get_s3_client()

@router.post("/get-presigned-url")
async def get_presigned_url(req: PreSignedRequest):
    try:
        image_id = str(uuid.uuid4())
        s3_key = f"{req.userId}/{req.collectionName}/{image_id}"
        # Generate presigned URL
        url = s3_client.generate_url(s3_key, 'image/*')

        item = {
            'userId': req.userId,
            'imageId': image_id,
            's3Key': s3_key,
            'collectionName': req.collectionName,
            'uploadTimestamp': datetime.datetime.now().isoformat()
        }

        dynamo_client.put_item(item)

        return {
            'imageId': image_id,
            'uploadUrl': url
        }
    
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

# add pagination support later
@router.get("/")
def list_images(userId: Optional[str] = None, collection: Optional[str] = None):
    key_expression = None

    if userId or collection:
        if userId:
            key_expression = Key('userId').eq(userId)
            if collection:
                key_expression = Key('userId').eq(userId) & Key('collectionName').eq(collection)
        print(key_expression)
        response = dynamo_client.query_items(key_expression=key_expression)
    else:
        response = dynamo_client.scan_items()

    # For each item, generate a presigned GET URL for download
    for item in response:
        try:
            item['downloadUrl'] = s3_client.generate_url( item['s3Key'], 'image/*', method='get_object')
        except Exception as e:
            traceback.print_exc()
            item['downloadUrl'] = None
    return response


@router.get("/{userId}/{imageId}")
def get_image(userId: str, imageId: str):
    try:
        response = dynamo_client.fetch_item({"userId": userId, "imageId": imageId})
        if not response:
            raise HTTPException(status_code=404, detail="Image metadata not found")
        presigned_get_url = s3_client.generate_url( response['s3Key'], 'image/*', method='get_object')
        
        return {"downloadUrl": presigned_get_url}
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{userId}/{imageId}")
def delete_image(userId: str, imageId: str):
    try:
        response = dynamo_client.fetch_item({"userId": userId, "imageId": imageId})
        if not response:
            raise HTTPException(status_code=404, detail="Image not found")

        # Delete from S3
        s3_client.delete_image(response['s3Key'])
        # Delete from DynamoDB
        dynamo_client.delete({"userId": userId, "imageId": imageId})

        return {"message": "Image deleted successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))