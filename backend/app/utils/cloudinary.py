import cloudinary
from cloudinary import uploader
from fastapi import UploadFile

cloudinary.config(
    cloud_name="dvizc6rqr",
    api_key="573867379317774",
    api_secret="ILVnTwpDsSwJDkG9TlFDLhRwE8A"
)

def upload_image(file: UploadFile):
    try:
        result = uploader.upload(file.file)
        return result.get("secure_url")
    except Exception as e:
        raise Exception(f"Cloudinary upload failed: {str(e)}")