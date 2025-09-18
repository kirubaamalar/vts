import bcrypt
from services import app,db
from flask import request,jsonify
from services.models.models import User, Role, Permission, Role_Permission, Company, Vehicle, TrackingData
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from flasgger import swag_from
from datetime import datetime ,timedelta
from services import logger
from utils.auth import authorize

swagger_loc=app.config['SWAGGER_LOC']
app.config['JWT_SECRET_KEY'] = 'tasmac'
expires=app.config['JWT_ACCESS_TOKEN_EXPIRES']
jwt = JWTManager(app)
url=app.config['API_URL']

@app.route(url+"/login",methods=['PUT'])
@swag_from(swagger_loc+"/user/login.yml")
def login(*args):
    try:
        data=request.get_json()
        username=data['username']
        password=data['password']
        user = User.query.filter_by(username=username).first()
        if not user:
            return jsonify({"type": "failure", "message": "User not found"}), 404

        #if password!= user.password:
        if not bcrypt.checkpw(password.encode('utf-8'), user.password.encode('utf-8')):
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

        logger.info (f"logged in id:{user.user_id}")
        return jsonify({"type": "success", "message": "Login successful", "data": data,'token': f'Bearer {access_token}'}), 200
    except Exception as e:
        print(e)
        return jsonify({"message": "Something Went Wrong!!!", "type": "failure"}), 400

@app.route(url+"/user/create", methods=['POST'])
@swag_from(swagger_loc+"/user/create_user.yml")
@authorize(["subuser", "admin"])
def create_user(user_id):
    try:
        data = request.get_json()
        username = data['username']
        password = data['password']
        company_name = data['company_name']
        role_name = data['role_name']
        contact_number = data['contact_number']

        if User.query.filter_by(username=username).first():
            return jsonify({"type": "failure", "message": "Username already exists"}), 409

        company=Company.query.filter_by(company_name=company_name).first()
        if not company:
            return jsonify({"type": "failure", "message": "company name error!!!"}), 409
        role=Role.query.filter_by(role_name=role_name).first()
        if not role:
            return jsonify({"type": "failure", "message": "role name error!!!"}), 409


        hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())

        new_user = User(
            username=username,
            password=hashed_password.decode('utf-8'),  # Stored as string
            company_id=company.company_id,
            role_id=role.role_id,
            contact_number=contact_number
            #last_active=datetime.utcnow()
        )

        db.session.add(new_user)
        db.session.commit()
        logger.info(f"User Created  ID:{new_user.user_id} accessed_by:{user_id}  ")
        return jsonify({"type": "success", "message": "User created successfully", "user_id": new_user.user_id}), 201

    except Exception as e:
        print(e)
        db.session.rollback()
        return jsonify({"message": "Something Went Wrong!!!", "type": "failure"}), 400

@app.route(url+"/users/all", methods=['GET'])
@swag_from(swagger_loc+"/user/get_all_users.yml")
@authorize(["subuser", "admin"])
def get_all_users(user_id):
    try:
        users = User.query.all()
        user_list=[]
        for user in users:
            company=Company.query.filter_by(company_id=user.company_id).first()
            role=Role.query.filter_by(role_id=user.role_id).first()

            user_data=  {
                "user_id": user.user_id,
                "username": user.username,
                "company": company.company_name,
                "role": role.role_name,
                "contact_number":user.contact_number
            }
            user_list.append(user_data)

        return jsonify({"type": "success", "users": user_list}), 200

    except Exception as e:
        return jsonify({"message": "Something Went Wrong!!!", "type": "failure"}), 500


@app.route(url+"/user/update/<int:userid>", methods=['PUT'])
@swag_from(swagger_loc + "/user/update_user.yml")
@authorize(["subuser", "admin"])
def update_user(user_id,userid):
    try:

        user = User.query.get(userid)
        if not user:
            return jsonify({"type": "failure", "message": "User not found"}), 404


        data = request.get_json()

        if 'username' in data:
            if User.query.filter(User.username == data['username'], User.user_id != userid).first():
                return jsonify({"type": "failure", "message": "Username already exists"}), 409
            user.username = data['username']

        if 'password' in data:
            hashed_password = bcrypt.hashpw(data['password'].encode('utf-8'), bcrypt.gensalt())
            user.password = hashed_password.decode('utf-8')  # Store as string

        if 'contact_number' in data:
            if User.query.filter(User.contact_number == data['contact_number'], User.user_id != userid).first():
                return jsonify({"type": "failure", "message": "contact number already exists"}), 409
            user.contact_number = data['contact_number']

        if 'company_name' in data:
            company=Company.query.filter_by(company_name=data['company_name']).first()
            if company:
                user.company_id = company.company_id
            else:
                return jsonify({"message": "company name error!!!", "type": "failure"}), 500

        if 'role_name' in data:
            role = Role.query.filter_by(company_name=data['role_name']).first()
            if role:
                user.role_id = role.role_id
            else:
                return jsonify({"message": "role name error!!!", "type": "failure"}), 500

        user.modified_on = datetime.now()
        user.modified_by = user_id
        db.session.commit()

        logger.info(f"User Updated  ID:{user.user_id} accessed_by:{user_id}  ")
        return jsonify({"type": "success", "message": "User updated successfully"}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({"message": "Something Went Wrong!!!", "type": "failure"}), 500


@app.route(url+"/user/delete/<int:userid>", methods=['DELETE'])
@swag_from(swagger_loc+"/user/delete_user.yml")
@authorize(["subuser", "admin"])
def delete_user(user_id,userid):
    try:
        user = User.query.get(userid)
        if not user:
            return jsonify({"type": "failure", "message": "User not found"}), 404

        db.session.delete(user)
        db.session.commit()
        logger.info(f"User Deleted  ID:{user.user_id} accessed_by:{user_id}  ")
        return jsonify({"type": "success", "message": "User deleted successfully"}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({"message": "Something Went Wrong!!!", "type": "failure"}), 500

#Get by User Id
@app.route(url+"/users/getById/<int:userid>", methods=['GET'])
@swag_from(swagger_loc+"/user/get_user_by_id.yml")
@authorize(["subuser", "admin"])
def get_user_by_id(user_id,userid):
    try:
        user = User.query.get(userid)

        if not user:
            return jsonify({"message": "User not found", "type": "failure"}), 404
        company=Company.query.filter_by(company_id=user.company_id).first()
        role=Role.query.filter_by(role_id=user.role_id).first()
        user_data = {
            "user_id": user.user_id,
            "username": user.username,
            "company_name": company.company_name,
            "role_name": role.role_name,
            "contact_number":user.contact_number
           # "last_active": user.last_active.strftime('%Y-%m-%d %H:%M:%S') if user.last_active else None
        }

        return jsonify({"type": "success", "user": user_data}), 200

    except Exception as e:
        return jsonify({"message": "Something Went Wrong!!!", "type": "failure"}), 500
