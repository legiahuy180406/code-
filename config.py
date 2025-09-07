import os

class Config:
    # Khóa bí mật JWT, thay thế bằng một chuỗi ngẫu nhiên và phức tạp
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY') or 'super-secret-key-that-should-be-kept-safe'
