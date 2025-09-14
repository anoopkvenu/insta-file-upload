import boto3
from botocore.exceptions import ClientError
from config import ENV

class S3UploadService:
    def __init__(self, bucket_name: str, region: str, access_key: str, secret_key: str):
        self.bucket = bucket_name
        if ENV == 'development':
            self.s3_client = boto3.client(
                's3',
                region_name=region,
                aws_access_key_id=access_key,
                aws_secret_access_key=secret_key,
                endpoint_url='http://localhost:4566'  # LocalStack endpoint
            )
        else:
            self.s3_client = boto3.client(
                's3',
                region_name=region,
                aws_access_key_id=access_key,
                aws_secret_access_key=secret_key
            )

    def generate_url(self, key: str, content_type: str, method: str = "put_object", expires_in: int = 900) -> str:
        try:
            params = {
                'Bucket': self.bucket,
                'Key': key
            }
            if method == "put_object":
                params['ContentType'] = content_type
            url = self.s3_client.generate_presigned_url(
                ClientMethod= method,
                Params=params,
                ExpiresIn=expires_in
            )
            return url
        except ClientError as e:
            raise RuntimeError("Failed to generate presigned URL") from e
        
    def delete_image(self, key: str):
        try:
            self.s3_client.delete_object(Bucket=self.bucket, Key=key)
        except ClientError as e:
            print(f"Error deleting object from S3: {e}")
            raise e
