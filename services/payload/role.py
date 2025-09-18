from datetime import timedelta
from flask import request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from flasgger import swag_from
from services import app, db, logger
from services.models.models import Role
from services.payload.user import swagger_loc
from utils.auth import authorize

url=app.config['API_URL']
@app.route(url+"/roles/create_role", methods=["POST"])
@authorize(["subuser", "admin"])
@swag_from(swagger_loc + "/role/create_role.yml")
def create_role(user_id,*args):

    try:
        # Get the request data
        data = request.get_json()
        role_name = data.get('role_name')

        if not role_name:
            return jsonify({"message": "role_name is required"}), 400

        # Check if role already exists
        if Role.query.filter_by(role_name=role_name).first():
            return jsonify({"message": "Role already exists"}), 400

        # Create and commit the role
        new_role = Role(role_name=role_name)
        db.session.add(new_role)
        db.session.commit()

        logger.info(f"Role created: id={new_role.role_id}, by user_id={user_id}")

        return jsonify({"message": "Role created successfully", "role_id": new_role.role_id}), 201

    except Exception as e:
        logger.error(f"Error creating role: {e}")
        db.session.rollback()  # Ensures rollback on failure
        return jsonify({"message": "Something went wrong", "type": "failure"}), 500  # Use 500 for server errors




# Get All Roles
@app.route(url+"/roles/get_roles", methods=["GET"])
@swag_from(swagger_loc+"/role/get_role.yml")

@authorize(["subuser", "admin"])
def get_roles(*args):
    try:
        # Fetch the roles from the database
        roles = Role.query.all()

        # Return the roles in a structured JSON response
        return jsonify([{"role_id": role.role_id, "role_name": role.role_name} for role in roles]), 200
    except Exception as e:
        print(f"Error in get_roles route: {e}")
        return jsonify({"message": "Something went wrong", "type": "failure"}), 400


# Get Role by ID
@app.route(url+"/roles/getby_role_id/<int:role_id>", methods=["GET"])
@swag_from(swagger_loc+"/role/get_byid.yml")
@authorize(["subuser", "admin"])

def get_role(role_id):
    try:
        role = Role.query.get_or_404(role_id)
        return jsonify({"role_id": role.role_id, "role_name": role.role_name}), 200
    except Exception as e:
        print(e)
        return jsonify({"message": "Role not found", "type": "failure"}), 404


# Update Role
@app.route(url+"/roles/update_roles/<int:role_id>", methods=["PUT"])
@swag_from(swagger_loc + "/role/update_role.yml")
@authorize(["subuser", "admin"])

def update_role(role_id,user_id,*args):

    try:
        data = request.get_json()
        role = Role.query.get_or_404(role_id)  # Fetch role, return 404 if not found

        if not data.get("role_name"):
            return jsonify({"message": "role_name is required"}), 400

        role.role_name = data["role_name"]
        db.session.commit()

        logger.info(f"Role updated: id={role.role_id}, by user_id={user_id}")

        return jsonify({"message": "Role updated successfully", "role_id": role.role_id}), 200

    except Exception as e:
        logger.error(f"Error updating role: {e}")
        db.session.rollback()  # Ensure rollback on failure
        return jsonify({"message": "Something went wrong", "type": "failure"}), 500  # Use 500 for server errors

# Delete Role
@app.route(url+"/roles/del_roles/<int:role_id>", methods=["DELETE"])
@swag_from(swagger_loc + "/role/del_role.yml")
@authorize(["subuser", "admin"])

def delete_role(role_id,user_id,*args):

    try:
        role = Role.query.get_or_404(role_id)  # Fetch role, return 404 if not found
        db.session.delete(role)
        db.session.commit()

        logger.info(f"Role deleted: id={role_id}, by user_id={user_id}")

        return jsonify({"message": "Role deleted successfully"}), 200

    except Exception as e:
        logger.error(f"Error deleting role: {e}")
        db.session.rollback()  # Ensure rollback on failure
        return jsonify({"message": "Something went wrong", "type": "failure"}), 500  # Use 500 for server errors

