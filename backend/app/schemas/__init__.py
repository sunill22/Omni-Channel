# Export all schemas for easy import in routes
from .product import ProductCreate, ProductUpdate, ProductResponse
from .variant import VariantCreate, VariantResponse
from .user import UserCreate, UserLogin, UserResponse
from .otp import OTPVerify