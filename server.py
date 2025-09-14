

from fastapi import FastAPI
from api.v1 import image

app = FastAPI()

# Main API endpoints
app.include_router(image.router, prefix="/api/v1/images", tags=["images"])