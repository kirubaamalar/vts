from flask import request, jsonify
from flasgger import swag_from
from services import app, db, logger
from services.models.models import Module
from services.payload.user import swagger_loc
from utils.auth import authorize

url = app.config['API_URL']

# Create Module
@app.route(url + "/modules/create", methods=["POST"])
@swag_from(swagger_loc + "/module/create.yml")
@authorize(["subuser", "admin", "customeradmin"])
def create_module(user_id, *args):
    try:
        data = request.get_json()
        module_name = data.get('module_name')

        if not module_name:
            return jsonify({"message": "Module name is required"}), 400

        # Check if module already exists
        existing_module = Module.query.filter_by(module_name=module_name).first()
        if existing_module:
            return jsonify({
                "message": "Module already exists",
                "module_id": existing_module.id
            }), 409  # HTTP 409 Conflict

        # Create new module
        new_module = Module(module_name=module_name)
        db.session.add(new_module)
        db.session.commit()
        logger.info(f"Module created: id={new_module.id}, by user_id={user_id}")

        return jsonify({
            "message": "Module created successfully",
            "module_id": new_module.id
        }), 201

    except Exception as e:
        logger.error(f"Error creating module: {e}")
        db.session.rollback()
        return jsonify({"message": "Something went wrong", "type": "failure"}), 500



# Get All Modules
@app.route(url + "/modules", methods=["GET"])
@swag_from(swagger_loc + "/module/get_all.yml")
@authorize(["subuser", "admin", "customeradmin"])
def get_modules(user_id, *args):
    try:
        modules = Module.query.all()
        modules_list = [{
            "id": module.id,
            "module_name": module.module_name
        } for module in modules]
        return jsonify(modules_list), 200
    except Exception as e:
        logger.error(f"Error getting modules: {e}")
        return jsonify({"message": "Something went wrong", "type": "failure"}), 400


# Get Module by ID
@app.route(url + "/modules/<int:module_id>", methods=["GET"])
@swag_from(swagger_loc + "/module/get_by_id.yml")
@authorize(["subuser", "admin", "customeradmin"])
def get_module(module_id, user_id, *args):
    try:
        module = Module.query.get_or_404(module_id)
        return jsonify({
            "id": module.id,
            "module_name": module.module_name
        }), 200
    except Exception as e:
        logger.error(f"Error fetching module: {e}")
        return jsonify({"message": "Module not found", "type": "failure"}), 404


# Update Module
@app.route(url + "/modules/update/<int:module_id>", methods=["PUT"])
@swag_from(swagger_loc + "/module/update.yml")
@authorize(["subuser", "admin", "customeradmin"])
def update_module(module_id, user_id, *args):
    try:
        data = request.get_json()
        module = Module.query.get_or_404(module_id)

        if not data.get("module_name"):
            return jsonify({"message": "Module name is required"}), 400

        module.module_name = data.get("module_name", module.module_name)
        db.session.commit()
        logger.info(f"Module updated: id={module.id}, by user_id={user_id}")

        return jsonify({
            "message": "Module updated successfully",
            "module_id": module.id
        }), 200

    except Exception as e:
        logger.error(f"Error updating module: {e}")
        db.session.rollback()
        return jsonify({"message": "Something went wrong", "type": "failure"}), 500


# Delete Module
@app.route(url + "/modules/delete/<int:module_id>", methods=["DELETE"])
@swag_from(swagger_loc + "/module/delete.yml")
@authorize(["subuser", "admin", "customeradmin"])
def delete_module(module_id, user_id, *args):
    try:
        module = Module.query.get_or_404(module_id)
        db.session.delete(module)
        db.session.commit()
        logger.info(f"Module deleted: id={module_id}, by user_id={user_id}")
        return jsonify({"message": "Module deleted successfully"}), 200
    except Exception as e:
        logger.error(f"Error deleting module: {e}")
        db.session.rollback()
        return jsonify({"message": "Something went wrong", "type": "failure"}), 500
