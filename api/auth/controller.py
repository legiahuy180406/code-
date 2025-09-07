from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from werkzeug.security import generate_password_hash, check_password_hash

# T\u1EA1o m\u1ED9t Blueprint cho c\u00E1c route li\u00EAn quan \u0111\u1EBFn x\u00E1c th\u1EF1c
auth_bp = Blueprint('auth_bp', __name__)

# M\u1ED9t "c\u01A1 s\u1EDF d\u1EEF li\u1EC7u" \u0111\u01A1n gi\u1EA3n trong b\u1ED9 nh\u1EDB \u0111\u1EC3 l\u01B0u ng\u01B0\u1EDDi d\u00F9ng.
# TRONG M\u1ED8T \u1EE8NG D\u1EE4NG TH\u1EF0C T\u1EBE, B\u1EA0N PH\u1EA2I S\u1EEC D\u1EE4NG M\u1ED8T C\u01A0 S\u1EDE D\u1EE4 LI\u1EC6U NH\u01AF PostgreSQL HO\u1EB6C MongoDB.
users_db = {}

@auth_bp.route('/register', methods=['POST'])
def register():
    """\u0110i\u1EC3m cu\u1ED1i \u0111\u1EC3 \u0111\u0103ng k\u00FD ng\u01B0\u1EDDi d\u00F9ng m\u1EDBi."""
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    if not username or not password:
        return jsonify({"msg": "Username v\u00E0 password l\u00E0 b\u1EAFt bu\u1ED9c"}), 400

    if username in users_db:
        return jsonify({"msg": "Username \u0111\u00E3 t\u1ED3n t\u1EA1i"}), 409

    # M\u00E3 h\u00F3a m\u1EADt kh\u1EA9u \u0111\u1EC3 \u0111\u1EA3m b\u1EA3o an to\u00E0n tr\u01B0\u1EDBc khi l\u01B0u.
    hashed_password = generate_password_hash(password)
    users_db[username] = {"password": hashed_password}

    return jsonify({"msg": "Ng\u01B0\u1EDDi d\u00F9ng \u0111\u00E3 \u0111\u01B0\u1EE3c t\u1EA1o th\u00E0nh c\u00F4ng"}), 201

@auth_bp.route('/login', methods=['POST'])
def login():
    """\u0110i\u1EC3m cu\u1ED1i \u0111\u1EC3 \u0111\u0103ng nh\u1EADp ng\u01B0\u1EDDi d\u00F9ng."""
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    user = users_db.get(username)

    # X\u00E1c minh username v\u00E0 password
    if user and check_password_hash(user['password'], password):
        # T\u1EA1o m\u1ED9t JWT access token v\u00E0 tr\u1EA3 v\u1EC1 cho client.
        access_token = create_access_token(identity=username)
        return jsonify(access_token=access_token), 200
    else:
        return jsonify({"msg": "Username ho\u1EB7c password kh\u00F4ng h\u1EE3p l\u1EC7"}), 401

@auth_bp.route('/protected', methods=['GET'])
@jwt_required()
def protected_route():
    """M\u1ED9t v\u00ED d\u1EE5 v\u1EC1 route y\u00EAu c\u1EA7u m\u1ED9t JWT h\u1EE3p l\u1EC7 \u0111\u1EC3 truy c\u1EADp."""
    # L\u1EA5y \u0111\u1ECBnh danh c\u1EE7a ng\u01B0\u1EDDi d\u00F9ng hi\u1EC7n t\u1EA1i t\u1EEB token
    current_user = get_jwt_identity()
    return jsonify(logged_in_as=current_user), 200