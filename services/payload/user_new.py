from werkzeug.security import generate_password_hash

from services import app,db
from flask import request,jsonify
from services.models.models import User, Role, Permission, Role_Permission, Company, Vehicle, TrackingData
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from flasgger import swag_from
from datetime import datetime ,timedelta

swagger_loc=app.config['SWAGGER_LOC']
app.config['JWT_SECRET_KEY'] = 'tasmac'
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(minutes=30)
jwt = JWTManager(app)

@app.route("/tasmac/tracking/login",methods=['PUT'])
@swag_from(swagger_loc+"/user/login.yml")
def login(*args):
    try:
        data=request.get_json()
        username=data['username']
        password=data['password']
        user = User.query.filter_by(username=username).first()
        if not user:
            return jsonify({"type": "failure", "message": "User not found"}), 404

        if password!= user.password:
            return jsonify({"error": "Incorrect password"}), 401
        role=Role.query.filter_by(role_id=user.role_id).first()
        RP=Role_Permission.query.filter_by(role_id=role.role_id).all()
        permission_ids = [rp.permission_id for rp in RP]
        permissions = Permission.query.filter(Permission.permission_id.in_(permission_ids)).all()
        access_data = {}
        for i in permissions:
            access_data[i.permission_name]=i.permission_type

        data={}
        data['usename']=username
        data['user_type']=role.role_name
        data['access_control']=access_data
        access_token = create_access_token(identity=username)
        vehicles=Vehicle.query.filter_by(company_id=user.company_id).all()

        vehicle_ids = [vehicle.vehicle_id for vehicle in vehicles]
        tracking_data = TrackingData.query.with_entities(
            TrackingData.vehicle_reg_no,
            TrackingData.imei,
            TrackingData.date,
            TrackingData.time,
            TrackingData.latitude,
            TrackingData.latitude_dir,
            TrackingData.longitude,
            TrackingData.longitude_dir,
            TrackingData.speed
        ).filter(TrackingData.vehicle_reg_no.in_(vehicle_ids)).all()

        return jsonify({"type": "success", "message": "Login successful", "data": data,'token': f'Bearer {access_token}','tracking_data':tracking_data}), 200
    except Exception as e:
        print(e)
        return jsonify({"message": "Something Went Wrong!!!", "type": "failure"}), 400


@app.route("/tasmac/tracking/dashboard",methods=['GET'])
@swag_from(swagger_loc+"/user/dashboard.yml")
@jwt_required()
def dashboard(*args):
    current_user = get_jwt_identity()
    return jsonify(logged_in_as=current_user), 200

@app.route("/user/create", methods=['POST'])
@swag_from(swagger_loc+"/user/create_user.yml")
@jwt_required()
def create_user():
    try:
        data = request.get_json()
        username = data['username']
        password = data['password']
        company_id = data['company_id']
        role_id = data['role_id']

        if User.query.filter_by(username=username).first():
            return jsonify({"type": "failure", "message": "Username already exists"}), 409

        hashed_password = generate_password_hash(password)  # Hashing password for security

        new_user = User(
            username=username,
            password=hashed_password,
            company_id=company_id,
            role_id=role_id,
            last_active=datetime.utcnow()
        )

        db.session.add(new_user)
        db.session.commit()

        return jsonify({"type": "success", "message": "User created successfully", "user_id": new_user.user_id}), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({"message": "Something Went Wrong!!!", "type": "failure"}), 400

@app.route("/users/all", methods=['GET'])
@swag_from(swagger_loc+"/user/get_all_users.yml")
@jwt_required()
def get_all_users():
    try:
        users = User.query.all()

        user_list = [
            {
                "user_id": user.user_id,
                "username": user.username,
                "password": user.password,  # Including password
                "company_id": user.company_id,
                "role_id": user.role_id,
                "last_active": user.last_active.strftime('%Y-%m-%d %H:%M:%S') if user.last_active else None
            }
            for user in users
        ]

        return jsonify({"type": "success", "users": user_list}), 200

    except Exception as e:
        return jsonify({"message": "Something Went Wrong!!!", "type": "failure"}), 500


@app.route("/user/update/<int:user_id>", methods=['PUT'])
@swag_from(swagger_loc + "/user/update_user.yml")
@jwt_required()
def update_user(user_id):
    try:
        user = User.query.get(user_id)
        if not user:
            return jsonify({"type": "failure", "message": "User not found"}), 404

        data = request.get_json()

        if 'username' in data:
            if User.query.filter(User.username == data['username'], User.user_id != user_id).first():
                return jsonify({"type": "failure", "message": "Username already exists"}), 409
            user.username = data['username']

        if 'password' in data:
            user.password = generate_password_hash(data['password'])  # Hashing for security

        if 'company_id' in data:
            user.company_id = data['company_id']

        if 'role_id' in data:
            user.role_id = data['role_id']

        if 'last_active' in data:
            user.last_active = datetime.strptime(data['last_active'], '%Y-%m-%d %H:%M:%S')

        db.session.commit()

        return jsonify({"type": "success", "message": "User updated successfully"}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({"message": "Something Went Wrong!!!", "type": "failure"}), 500


@app.route("/user/delete/<int:user_id>", methods=['DELETE'])
@swag_from(swagger_loc+"/user/delete_user.yml")
@jwt_required()
def delete_user(user_id):
    try:
        user = User.query.get(user_id)
        if not user:
            return jsonify({"type": "failure", "message": "User not found"}), 404

        db.session.delete(user)
        db.session.commit()

        return jsonify({"type": "success", "message": "User deleted successfully"}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({"message": "Something Went Wrong!!!", "type": "failure"}), 500
