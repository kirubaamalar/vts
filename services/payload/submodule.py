from flask import request, jsonify
from flasgger import swag_from
from services import app, db, logger
from services.models.models import Submodule, Module
from services.payload.user import swagger_loc
from utils.auth import authorize

url = app.config['API_URL']

# Create Submodule
@app.route(url + "/submodules/create", methods=["POST"])
@swag_from(swagger_loc + "/submodule/create.yml")
@authorize(["subuser", "admin", "customeradmin"])
def create_submodule(user_id, *args):
    try:
        data = request.get_json()
        module_id = data.get('module_id')
        submodule_name = data.get('submodule_name')

        if not module_id or not submodule_name:
            return jsonify({"message": "Module ID and Submodule name are required"}), 400

        # Check if module exists
        module = Module.query.get(module_id)
        if not module:
            return jsonify({"message": "Module not found"}), 404

        # Check if submodule already exists
        existing_submodule = Submodule.query.filter_by(module_id=module_id, submodule_name=submodule_name).first()
        if existing_submodule:
            return jsonify({
                "message": "Submodule already exists",
                "submodule_id": existing_submodule.id
            }), 409

        new_submodule = Submodule(module_id=module_id, submodule_name=submodule_name)
        db.session.add(new_submodule)
        db.session.commit()
        logger.info(f"Submodule created: id={new_submodule.id}, by user_id={user_id}")

        return jsonify({
            "message": "Submodule created successfully",
            "submodule_id": new_submodule.id
        }), 201

    except Exception as e:
        logger.error(f"Error creating submodule: {e}")
        db.session.rollback()
        return jsonify({"message": "Something went wrong", "type": "failure"}), 500


# Get All Submodules
@app.route(url + "/submodules", methods=["GET"])
@swag_from(swagger_loc + "/submodule/get_all.yml")
@authorize(["subuser", "admin", "customeradmin"])
def get_submodules(user_id, *args):
    try:
        submodules = Submodule.query.all()
        submodules_list = [{
            "id": submodule.id,
            "module_id": submodule.module_id,
            "submodule_name": submodule.submodule_name
        } for submodule in submodules]

        return jsonify(submodules_list), 200
    except Exception as e:
        logger.error(f"Error getting submodules: {e}")
        return jsonify({"message": "Something went wrong", "type": "failure"}), 400


# Get Submodule by ID
@app.route(url + "/submodules/<int:submodule_id>", methods=["GET"])
@swag_from(swagger_loc + "/submodule/get_by_id.yml")
@authorize(["subuser", "admin", "customeradmin"])
def get_submodule(submodule_id, user_id, *args):
    try:
        submodule = Submodule.query.get_or_404(submodule_id)
        return jsonify({
            "id": submodule.id,
            "module_id": submodule.module_id,
            "submodule_name": submodule.submodule_name
        }), 200
    except Exception as e:
        logger.error(f"Error fetching submodule: {e}")
        return jsonify({"message": "Submodule not found", "type": "failure"}), 404


# Update Submodule
@app.route(url + "/submodules/update/<int:submodule_id>", methods=["PUT"])
@swag_from(swagger_loc + "/submodule/update.yml")
@authorize(["subuser", "admin", "customeradmin"])
def update_submodule(submodule_id, user_id, *args):
    try:
        data = request.get_json()
        submodule = Submodule.query.get_or_404(submodule_id)

        if not data.get("submodule_name"):
            return jsonify({"message": "Submodule name is required"}), 400

        submodule.submodule_name = data.get("submodule_name", submodule.submodule_name)
        db.session.commit()
        logger.info(f"Submodule updated: id={submodule.id}, by user_id={user_id}")

        return jsonify({
            "message": "Submodule updated successfully",
            "submodule_id": submodule.id
        }), 200

    except Exception as e:
        logger.error(f"Error updating submodule: {e}")
        db.session.rollback()
        return jsonify({"message": "Something went wrong", "type": "failure"}), 500


# Delete Submodule
@app.route(url + "/submodules/delete/<int:submodule_id>", methods=["DELETE"])
@swag_from(swagger_loc + "/submodule/delete.yml")
@authorize(["subuser", "admin", "customeradmin"])
def delete_submodule(submodule_id, user_id, *args):
    try:
        submodule = Submodule.query.get_or_404(submodule_id)
        db.session.delete(submodule)
        db.session.commit()
        logger.info(f"Submodule deleted: id={submodule_id}, by user_id={user_id}")
        return jsonify({"message": "Submodule deleted successfully"}), 200
    except Exception as e:
        logger.error(f"Error deleting submodule: {e}")
        db.session.rollback()
        return jsonify({"message": "Something went wrong", "type": "failure"}), 500
