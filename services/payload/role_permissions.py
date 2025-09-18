from services import app, db, logger
from flask import request, jsonify
from services.models.models import RolePermissions, Role,Module,Submodule
from flask_jwt_extended import jwt_required,get_jwt_identity
from flasgger import swag_from
from services.payload.user import swagger_loc
from utils.auth import authorize

url = app.config['API_URL']

#post method
@app.route(url + "/role-permissions/create", methods=["POST"])
@swag_from(swagger_loc + "/role_permissions/create_role_permissions.yml")
@authorize(["admin"])
def create_role_permission(user_id):
    try:
        data = request.get_json()

        if not data:
            return jsonify({"error": "Invalid JSON data"}), 400

        # Validate required fields
        if "role_name" not in data or "module_name" not in data:
            return jsonify({"error": "role_name and module_name are required"}), 400

        # Fetch Role
        role = Role.query.filter_by(role_name=data["role_name"]).first()
        if not role:
            return jsonify({"error": "Invalid role_name"}), 400

        # Fetch Module
        module = Module.query.filter_by(module_name=data["module_name"]).first()
        if not module:
            return jsonify({"error": "Invalid module_name"}), 400

        # Fetch Submodule (if provided)
        submodule = None
        if "submodule_name" in data and data["submodule_name"]:
            submodule = Submodule.query.filter_by(submodule_name=data["submodule_name"], module_id=module.id).first()
            if not submodule:
                return jsonify({"error": "Invalid submodule_name"}), 400

        # Check for existing permission to prevent duplicates
        existing_permission = RolePermissions.query.filter_by(
            role_id=role.role_id, module_id=module.id, submodule_id=submodule.id if submodule else None
        ).first()

        if existing_permission:
            return jsonify({"error": "Role permission already exists"}), 409

        # Create and save role permission
        new_permission = RolePermissions(
            role_id=role.role_id,
            module_id=module.id,
            submodule_id=submodule.id if submodule else None,
            create_permission=data.get("create_permission", False),
            read_permission=data.get("read_permission", False),
            update_permission=data.get("update_permission", False),
            delete_permission=data.get("delete_permission", False),
            approval_permission=data.get("approval_permission", False)
        )

        db.session.add(new_permission)
        db.session.commit()

        logger.info(f"Role Permission Created - ID:{new_permission.id}, Role:{role.role_name}, Accessed by:{user_id}")

        return jsonify({
            "message": "Role permission created successfully",
            "id": new_permission.id,
            "role_name": role.role_name,
            "module_name": module.module_name,
            "submodule_name": submodule.submodule_name if submodule else None,
            "create_permission": new_permission.create_permission,
            "read_permission": new_permission.read_permission,
            "update_permission": new_permission.update_permission,
            "delete_permission": new_permission.delete_permission,
            "approval_permission": new_permission.approval_permission
        }), 201

    except Exception as e:
        db.session.rollback()
        logger.error(f"Error creating role permission: {str(e)}")
        return jsonify({"message": "Something Went Wrong!!!", "error": str(e)}), 500


#.....Get all method.....
@app.route(url + "/role-permissions/all", methods=['GET'])
@swag_from(swagger_loc + "/role_permissions/get_all_role_permissions.yml")
@authorize(["admin"])
def get_all_role_permissions(user_id):
    try:
        role_permissions = RolePermissions.query.all()
        role_permission_list = []

        for permission in role_permissions:
            permission_data = {
                'id': permission.id,
                'role_id': permission.role_id,
                'module_id': permission.module_id,
                'submodule_id': permission.submodule_id,
                'create_permission': permission.create_permission,
                'read_permission': permission.read_permission,
                'update_permission': permission.update_permission,
                'delete_permission': permission.delete_permission,
                'approval_permission': permission.approval_permission,
            }
            role_permission_list.append(permission_data)

        return jsonify({"type": "success", "role_permissions": role_permission_list}), 200

    except Exception as e:
        logger.error(f"Error fetching role permissions: {str(e)}")
        return jsonify({"message": "Something Went Wrong!!!", "type": "failure"}), 400

#.....Get by id.....
@app.route(url + "/role-permissions/getById/<int:permission_id>", methods=['GET'])
@swag_from(swagger_loc + "/role_permissions/get_role_permissions_by_id.yml")
@authorize(["admin"])
def get_role_permission_by_id(user_id, permission_id):
    try:
        permission = RolePermissions.query.get(permission_id)

        if not permission:
            return jsonify({"message": "Role Permission not found", "type": "failure"}), 404

        permission_data = {
            'id': permission.id,
            'role_id': permission.role_id,
            'module_id': permission.module_id,
            'submodule_id': permission.submodule_id,
            'create_permission': permission.create_permission,
            'read_permission': permission.read_permission,
            'update_permission': permission.update_permission,
            'delete_permission': permission.delete_permission,
            'approval_permission': permission.approval_permission,
        }

        return jsonify({"type": "success", "role_permission": permission_data}), 200

    except Exception as e:
        logger.error(f"Error fetching role permission by ID: {str(e)}")
        return jsonify({"message": "Something Went Wrong!!!", "type": "failure"}), 500

#.....Delete Method.....
@app.route(url + "/role-permissions/delete/<int:permission_id>", methods=['DELETE'])
@swag_from(swagger_loc + "/role_permissions/delete_role_permissions.yml")
@authorize(["admin"])
def delete_role_permission(user_id, permission_id):
    try:
        permission = RolePermissions.query.get(permission_id)

        if not permission:
            return jsonify({"type": "failure", "message": "Role Permission not found"}), 404

        db.session.delete(permission)
        db.session.commit()
        logger.info(f"Role Permission Deleted - ID:{permission.id} accessed_by:{user_id}")

        return jsonify({"type": "success", "message": "Role Permission deleted successfully"}), 200

    except Exception as e:
        db.session.rollback()
        logger.error(f"Error deleting role permission: {str(e)}")
        return jsonify({"message": "Something Went Wrong!!!", "type": "failure"}), 400

#.....Update method.....
url = app.config['API_URL']
@app.route(url + "/role-permissions/update/<int:permission_id>", methods=['PUT'])
@swag_from(swagger_loc + "/role_permissions/update_role_permissions.yml")
@authorize(["admin"])
def update_role_permission(user_id, permission_id):
    try:
        data = request.get_json()
        permission = RolePermissions.query.get(permission_id)

        if not permission:
            return jsonify({"type": "failure", "message": "Role Permission not found"}), 404

        permission.role_id = data.get('role_id', permission.role_id)
        permission.module_id = data.get('module_id', permission.module_id)
        permission.submodule_id = data.get('submodule_id', permission.submodule_id)
        permission.create_permission = data.get('create_permission', permission.create_permission)
        permission.read_permission = data.get('read_permission', permission.read_permission)
        permission.update_permission = data.get('update_permission', permission.update_permission)
        permission.delete_permission = data.get('delete_permission', permission.delete_permission)
        permission.approval_permission = data.get('approval_permission', permission.approval_permission)

        db.session.commit()
        logger.info(f"Role Permission Updated - ID:{permission.id} accessed_by:{user_id}")

        return jsonify({"type": "success", "message": "Role Permission updated successfully", "id": permission.id}), 200

    except Exception as e:
        db.session.rollback()
        logger.error(f"Error updating role permission: {str(e)}")
        return jsonify({"message": "Something Went Wrong!!!", "type": "failure"}), 400

