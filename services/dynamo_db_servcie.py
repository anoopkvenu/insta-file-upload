import boto3
from botocore.exceptions import ClientError
from config import ENV

class DynamoDBService:
    def __init__(self, table_name: str, region: str, access_key: str, secret_key: str):
        self.table_name = table_name
        if ENV == 'development':
            self.dynamodb = boto3.resource(
                'dynamodb',
                region_name=region,
                aws_access_key_id=access_key,
                aws_secret_access_key=secret_key,
                endpoint_url='http://localhost:4566'  # LocalStack endpoint
            )
        else:
            self.dynamodb = boto3.resource(
                'dynamodb',
                region_name=region,
                aws_access_key_id=access_key,
                aws_secret_access_key=secret_key
            )
        self.table = self.dynamodb.Table(table_name)

    def put_item(self, item: dict):
        try:
            self.table.put_item(Item=item)
        except ClientError as e:
            print(f"Error putting item in DynamoDB: {e}")
            raise e
    
    def query_items(self, key_expression):
        try:
            response = self.table.query(IndexName="lsx_collection_name", KeyConditionExpression=key_expression)
            return response.get('Items', [])
        except ClientError as e:
            print(f"Error querying items in DynamoDB: {e}")
            raise e
        
    def fetch_item(self, key_dict: dict):
        try:
            response = self.table.get_item(Key=key_dict)
            return response.get('Item', None)
        except ClientError as e:
            print(f"Error getting item from DynamoDB: {e}")
            raise e
        
    def scan_items(self, filter_expression=None):
        try:
            if filter_expression:
                response = self.table.scan(
                    FilterExpression=filter_expression
                )
            else:
                response = self.table.scan()
            return response.get('Items', [])
        except ClientError as e:
            print(f"Error scanning items in DynamoDB: {e}")
            raise e
        
    def delete(self, key: dict):
        try:
            self.table.delete_item(Key=key)
        except ClientError as e:
            print(f"Error deleting item from DynamoDB: {e}")
            raise e