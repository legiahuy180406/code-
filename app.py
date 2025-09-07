from flask import Flask
from flask_jwt_extended import JWTManager
from config import Config
from api.auth.controller import auth_bp

# Khởi tạo ứng dụng Flask
app = Flask(__name__)

# Nạp cấu hình từ lớp Config
app.config.from_object(Config)

# Khởi tạo Flask-JWT-Extended
jwt = JWTManager(app)

# Đăng ký Blueprint xác thực với tiền tố URL
app.register_blueprint(auth_bp, url_prefix='/api/auth')

if __name__ == '__main__':
    app.run(debug=True)
