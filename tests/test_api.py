import sys
import os
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__) + '/..'))


import pytest
from fastapi.testclient import TestClient
from server import app

client = TestClient(app)

def test_get_presigned_url():
    payload = {
        "userId": "testuser",
        "collectionName": "default"
    }
    response = client.post("/api/v1/images/get-presigned-url", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "imageId" in data
    assert "uploadUrl" in data

def test_list_images():
    response = client.get("/api/v1/images/", params={"userId": "testuser", "collectionName": "default"})
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_get_presigned_download_url():
    # This test assumes an image with these IDs exists; adjust as needed
    response = client.get("/api/v1/image/testuser/testimageid")
    print(response.status_code, response.text)
    assert response.status_code in [200, 404]

def test_delete_image():
    # This test assumes an image with these IDs exists; adjust as needed
    response = client.delete("/api/v1/image/testuser/testimageid")
    assert response.status_code in [200, 404]
