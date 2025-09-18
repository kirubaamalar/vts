from datetime import timedelta
from flask import request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from flasgger import swag_from
from services import app, db, logger
from services.models.models import Role,Permission
from services.payload.user import swagger_loc
from utils.auth import authorize
url=app.config['API_URL']

@app.route(url+"/permissions/create_permissions", methods=["POST"])
@swag_from(swagger_loc + "/permission/create_permission.yml")
@authorize(["subuser", "admin"])
def create_permission(user_id,*args):

    try:
        data = request.get_json()
        permission_name = data.get("permission_name")
        permission_type = data.get("permission_type")

        if not permission_name or not permission_type:
            return jsonify({"message": "Both permission_name and permission_type are required"}), 400

        # Check if permission already exists
        existing_permission = Permission.query.filter_by(permission_name=permission_name).first()
        if existing_permission:
            return jsonify({"message": "Permission already exists"}), 400

        # Create a new permission but don't commit yet
        new_permission = Permission(permission_name=permission_name, permission_type=permission_type)
        db.session.add(new_permission)

        # Ensure the session is clean before committing
        db.session.flush()  # Flush changes but don't commit
        db.session.commit()  # Commit only once

        logger.info(f"Permission created: id={new_permission.permission_id}, by user_id={user_id}")

        return jsonify({"message": "Permission created successfully", "permission_id": new_permission.permission_id}), 201

    except Exception as e:
        logger.error(f"Error creating permission: {e}")
        db.session.rollback()  # Ensure rollback on failure
        return jsonify({"message": "Something went wrong", "type": "failure"}), 500  # Use 500 for server errors


# Get All Permissions
@app.route(url+"/permissions/get_permissions", methods=["GET"])
@swag_from(swagger_loc+"/permission/get_permission.yml")

@authorize(["subuser", "admin"])
def get_permissions():
    try:
        permissions = Permission.query.all()
        return jsonify([{"permission_id": perm.permission_id, "permission_name": perm.permission_name, "permission_type": perm.permission_type} for perm in permissions]), 200
    except Exception as e:
        print(e)
        return jsonify({"message": "Something went wrong", "type": "failure"}), 400

# Get Permission by ID
@app.route(url+"/permissions/get_permissions_byid/<int:permission_id>", methods=["GET"])
@swag_from(swagger_loc+"/permission/getbyid_per.yml")
@authorize(["subuser", "admin"])

def get_permission(permission_id):
    try:
        permission = Permission.query.get_or_404(permission_id)
        return jsonify({"permission_id": permission.permission_id, "permission_name": permission.permission_name, "permission_type": permission.permission_type}), 200
    except Exception as e:
        print(e)
        return jsonify({"message": "Permission not found", "type": "failure"}), 404


# Update Permission
@app.route(url+"/permissions/update_permissions/<int:permission_id>", methods=["PUT"])
@swag_from(swagger_loc+"/permission/update_permission.yml")
@authorize(["subuser", "admin"])
def update_permission(permission_id,user_id,*args):

    try:
        data = request.get_json()
        permission = Permission.query.get_or_404(permission_id)
        permission.permission_name = data['permission_name']
        permission.permission_type = data['permission_type']
        db.session.commit()

        logger.info(f"permissions Updated: id={permission.permission_id}, by user_id={user_id}")





        return jsonify({"message": "Permission updated successfully", "permission_id": permission.permission_id}), 200
    except Exception as e:
        print(e)
        return jsonify({"message": "Something went wrong", "type": "failure"}), 400

# Delete Permission
@app.route(url+"/permissions/Del_permissions/<int:permission_id>", methods=["DELETE"])
@swag_from(swagger_loc+"/permission/del_permission.yml")

@authorize(["subuser", "admin"])
def delete_permission(permission_id,user_id,*args):

    try:
        permission = Permission.query.get_or_404(permission_id)
        db.session.delete(permission)
        db.session.commit()

        logger.info(f"permissions deleted: id={permission.permission_id}, by user_id={user_id}")



        return jsonify({"message": "Permission deleted successfully"}), 200
    except Exception as e:
        print(e)
        return jsonify({"message": "Something went wrong", "type": "failure"}), 400