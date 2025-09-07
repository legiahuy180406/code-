from flask import Flask, render_template_string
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

# Mã HTML được nhúng trực tiếp vào biến string
HTML_PAGE = """
<!DOCTYPE html>
<html lang="vi">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Kiểm tra API Xác thực</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <style>
        body {
            font-family: 'Inter', sans-serif;
        }
        .form-container {
            display: none;
        }
        .form-container.active {
            display: block;
        }
    </style>
</head>
<body class="bg-gray-100 flex items-center justify-center min-h-screen p-4">

    <div class="bg-white rounded-lg shadow-xl p-8 max-w-lg w-full">
        <h1 class="text-3xl font-bold text-center text-gray-800 mb-6">Xác thực người dùng</h1>
        
        <!-- Khu vực hiển thị thông báo -->
        <div id="messageBox" class="bg-blue-100 border border-blue-400 text-blue-700 px-4 py-3 rounded-lg relative hidden mb-6" role="alert">
            <span id="messageText" class="block sm:inline"></span>
        </div>

        <!-- Form Đăng ký -->
        <div id="registerContainer" class="form-container active">
            <h2 class="text-xl font-semibold text-gray-700 mb-4">1. Đăng ký</h2>
            <form id="registerForm" class="space-y-4">
                <div>
                    <label for="registerUsername" class="block text-sm font-medium text-gray-700">Tên đăng nhập:</label>
                    <input type="text" id="registerUsername" class="mt-1 block w-full px-3 py-2 bg-gray-50 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500" required>
                </div>
                <div>
                    <label for="registerPassword" class="block text-sm font-medium text-gray-700">Mật khẩu:</label>
                    <input type="password" id="registerPassword" class="mt-1 block w-full px-3 py-2 bg-gray-50 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500" required>
                </div>
                <button type="submit" class="w-full flex justify-center py-2 px-4 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500">
                    Đăng ký
                </button>
            </form>
        </div>

        <!-- Form Đăng nhập -->
        <div id="loginContainer" class="form-container">
            <h2 class="text-xl font-semibold text-gray-700 mb-4">2. Đăng nhập</h2>
            <form id="loginForm" class="space-y-4">
                <div>
                    <label for="loginUsername" class="block text-sm font-medium text-gray-700">Tên đăng nhập:</label>
                    <input type="text" id="loginUsername" class="mt-1 block w-full px-3 py-2 bg-gray-50 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500" required>
                </div>
                <div>
                    <label for="loginPassword" class="block text-sm font-medium text-gray-700">Mật khẩu:</label>
                    <input type="password" id="loginPassword" class="mt-1 block w-full px-3 py-2 bg-gray-50 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500" required>
                </div>
                <button type="submit" class="w-full flex justify-center py-2 px-4 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-green-600 hover:bg-green-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-green-500">
                    Đăng nhập
                </button>
            </form>
        </div>

        <!-- Khu vực kiểm tra route được bảo vệ -->
        <div id="protectedContainer" class="form-container">
            <h2 class="text-xl font-semibold text-gray-700 mb-4">3. Truy cập được bảo vệ</h2>
            <p id="tokenDisplay" class="bg-gray-200 text-gray-800 px-4 py-2 rounded-md break-all mb-4 hidden">
                <span class="font-bold">Token:</span> <span id="jwtToken"></span>
            </p>
            <button id="protectedButton" class="w-full flex justify-center py-2 px-4 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-purple-600 hover:bg-purple-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-purple-500">
                Truy cập Protected
            </button>
            <div id="protectedResult" class="mt-4 bg-gray-100 p-4 rounded-md hidden">
                <span class="font-semibold text-gray-700">Kết quả:</span> <pre id="protectedResultText" class="mt-2 text-gray-900 overflow-x-auto"></pre>
            </div>
            <button id="logoutButton" class="mt-4 w-full flex justify-center py-2 px-4 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-red-600 hover:bg-red-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-red-500">
                Đăng xuất
            </button>
        </div>
    </div>

    <script>
        const API_BASE_URL = 'http://127.0.0.1:5000/api/auth';
        let accessToken = null;

        const registerContainer = document.getElementById('registerContainer');
        const loginContainer = document.getElementById('loginContainer');
        const protectedContainer = document.getElementById('protectedContainer');

        const messageBox = document.getElementById('messageBox');
        const messageText = document.getElementById('messageText');
        const tokenDisplay = document.getElementById('tokenDisplay');
        const jwtToken = document.getElementById('jwtToken');
        const protectedResult = document.getElementById('protectedResult');
        const protectedResultText = document.getElementById('protectedResultText');

        function showContainer(containerId) {
            registerContainer.classList.remove('active');
            loginContainer.classList.remove('active');
            protectedContainer.classList.remove('active');
            document.getElementById(containerId).classList.add('active');
        }

        function showMessage(message, type = 'info') {
            messageText.textContent = message;
            messageBox.classList.remove('hidden', 'bg-red-100', 'bg-green-100', 'bg-blue-100', 'border-red-400', 'border-green-400', 'border-blue-400', 'text-red-700', 'text-green-700', 'text-blue-700');
            
            if (type === 'success') {
                messageBox.classList.add('bg-green-100', 'border-green-400', 'text-green-700');
            } else if (type === 'error') {
                messageBox.classList.add('bg-red-100', 'border-red-400', 'text-red-700');
            } else {
                messageBox.classList.add('bg-blue-100', 'border-blue-400', 'text-blue-700');
            }
            messageBox.classList.remove('hidden');
        }

        async function fetchAPI(url, method, body = null) {
            try {
                const options = {
                    method: method,
                    headers: {
                        'Content-Type': 'application/json',
                    },
                };
                if (body) {
                    options.body = JSON.stringify(body);
                }
                const response = await fetch(url, options);
                const data = await response.json();
                return { response, data };
            } catch (error) {
                console.error('Lỗi khi gọi API:', error);
                return { response: { ok: false }, data: { msg: 'Lỗi mạng hoặc server' } };
            }
        }

        document.getElementById('registerForm').addEventListener('submit', async (e) => {
            e.preventDefault();
            const username = document.getElementById('registerUsername').value;
            const password = document.getElementById('registerPassword').value;

            const { response, data } = await fetchAPI(`${API_BASE_URL}/register`, 'POST', { username, password });

            if (response.ok) {
                showMessage('Đăng ký thành công! Vui lòng đăng nhập.', 'success');
                showContainer('loginContainer');
                document.getElementById('loginUsername').value = username;
            } else {
                showMessage(data.msg, 'error');
            }
        });

        document.getElementById('loginForm').addEventListener('submit', async (e) => {
            e.preventDefault();
            const username = document.getElementById('loginUsername').value;
            const password = document.getElementById('loginPassword').value;

            const { response, data } = await fetchAPI(`${API_BASE_URL}/login`, 'POST', { username, password });

            if (response.ok) {
                accessToken = data.access_token;
                jwtToken.textContent = accessToken;
                tokenDisplay.classList.remove('hidden');
                showMessage('Đăng nhập thành công!', 'success');
                showContainer('protectedContainer');
            } else {
                showMessage(data.msg, 'error');
            }
        });

        document.getElementById('protectedButton').addEventListener('click', async () => {
            protectedResult.classList.add('hidden');
            if (!accessToken) {
                showMessage('Vui lòng đăng nhập trước!', 'error');
                return;
            }

            try {
                const response = await fetch(`${API_BASE_URL}/protected`, {
                    headers: {
                        'Authorization': `Bearer ${accessToken}`
                    }
                });
                const data = await response.json();
                
                protectedResultText.textContent = JSON.stringify(data, null, 2);
                protectedResult.classList.remove('hidden');

                if (!response.ok) {
                    showMessage('Lỗi truy cập. Token không hợp lệ hoặc đã hết hạn.', 'error');
                } else {
                    showMessage('Truy cập thành công!', 'success');
                }
            } catch (error) {
                showMessage('Lỗi mạng hoặc server.', 'error');
                console.error('Lỗi khi truy cập protected route:', error);
            }
        });

        document.getElementById('logoutButton').addEventListener('click', () => {
            accessToken = null;
            tokenDisplay.classList.add('hidden');
            protectedResult.classList.add('hidden');
            showMessage('Đăng xuất thành công!', 'info');
            showContainer('registerContainer');
        });

    </script>
</body>
</html>
"""

@app.route('/', methods=['GET'])
def index():
    """Tuyến đường để phục vụ trang HTML."""
    return render_template_string(HTML_PAGE)


if __name__ == '__main__':
    app.run(debug=True)
