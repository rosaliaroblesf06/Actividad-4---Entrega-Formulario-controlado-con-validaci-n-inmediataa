from flask import Flask, request, jsonify
from flask_cors import CORS
import jwt
from functools import wraps

app = Flask(__name__)
CORS(app)

secret_key = "secret"


@app.route('/login', methods=['POST'])
def login():

    username = request.json.get('username')
    password = request.json.get('password')

    if username is None or password is None:
        return jsonify({'message': 'Both username and password are required'}), 400

    if username == "rosalia" and password == "gatitos":

        token = jwt.encode(
            {'username': username},
            secret_key,
            algorithm='HS256'
        )

        return jsonify({'token': token})

    return jsonify({'message': 'Authentication failed'}), 401


def verify_token(func):

    @wraps(func)

    def wrapper(*args, **kwargs):

        token = request.headers.get("Authorization")

        if not token:
            return jsonify({"message": "Token not provided"}), 401

        token = token.replace("Bearer ", "")

        try:

            payload = jwt.decode(
                token,
                secret_key,
                algorithms=["HS256"]
            )

            request.username = payload["username"]

            return func(*args, **kwargs)

        except jwt.InvalidTokenError:
            return jsonify({"message": "Invalid token"}), 403

    return wrapper


@app.route("/protected")
@verify_token
def protected():

    return jsonify({
        "message": f"Bienvenido {request.username}"
    })


if __name__ == "__main__":
    app.run(debug=True)