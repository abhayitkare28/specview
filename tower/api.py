from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import os
import django
from asgiref.sync import sync_to_async

# Initialize Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'tower.settings')  # Replace with your settings module
django.setup()

from app2.models import StuNo  # Replace 'your_app' with your Django app name

app = FastAPI()

class StuNoRequest(BaseModel):
    str_number: str

@app.post("/post_stu_numbers/")
async def create_stu_number(stu: StuNoRequest):
    try:
        # Check if the str_number already exists
        exists = await sync_to_async(StuNo.objects.filter(str_number=stu.str_number).exists)()
        if exists:
            raise HTTPException(status_code=400, detail="str_number already exists")
        
        # Create the StuNo instance
        stu_instance = await sync_to_async(StuNo.objects.create)(str_number=stu.str_number)
        return {"id": stu_instance.id, "str_number": stu_instance.str_number}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal Server Error: {str(e)}")
