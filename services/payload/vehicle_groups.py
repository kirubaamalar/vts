from flask import request, jsonify
from flasgger import swag_from
from services import app, db, logger
from services.models.models import  Company, VehicleGroups
from services.payload.user import swagger_loc
from utils.auth import authorize

url = app.config['API_URL']


# **Create Vehicle Group**
@app.route(url + "/vehicle-groups/create", methods=["POST"])
@swag_from(swagger_loc + "/vehicle_groups/create.yml")
@authorize(["subuser", "admin", "customeradmin"])
def create_vehicle_group(user_id, *args):
    try:
        data = request.get_json()
        name = data.get('name')
        company_id = data.get('company_id')

        if not name or not company_id:
            return jsonify({"message": "Name and Company ID are required"}), 400

        # Check if the company exists
        company = Company.query.get(company_id)
        if not company:
            return jsonify({"message": "Company not found", "type": "failure"}), 400

        # **Check if a Vehicle Group with the same name already exists**
        existing_group = VehicleGroups.query.filter_by(name=name, company_id=company_id).first()
        if existing_group:
            return jsonify({"message": "Vehicle Group with this name already exists", "type": "failure"}), 400

        new_group = VehicleGroups(
            name=name,
            description=data.get('description'),
            company_id=company_id,
            created_by=user_id
        )
        db.session.add(new_group)
        db.session.commit()
        logger.info(f"Vehicle Group created: id={new_group.id}, by user_id={user_id}")

        return jsonify({
            "message": "Vehicle Group created successfully",
            "id": new_group.id
        }), 201

    except Exception as e:
        logger.error(f"Error creating vehicle group: {e}")
        db.session.rollback()  # **Ensure rollback is done**
        return jsonify({"message": "Something went wrong", "type": "failure"}), 500



# **Get All Vehicle Groups**
@app.route(url + "/vehicle-groups/get-all", methods=["GET"])
@swag_from(swagger_loc + "/vehicle_groups/get_all.yml")
@authorize(["subuser", "admin", "customeradmin"])
def get_vehicle_groups(user_id, *args):
    try:
        groups = VehicleGroups.query.all()
        group_list = [{
            "id": group.id,
            "name": group.name,
            "description": group.description,
            "company_id": group.company_id,
            "created_on": group.created_on,
            "created_by": group.created_by,
            "modified_on": group.modified_on,
            "modified_by": group.modified_by
        } for group in groups]

        return jsonify(group_list), 200

    except Exception as e:
        logger.error(f"Error getting vehicle groups: {e}")
        return jsonify({"message": "Something went wrong", "type": "failure"}), 500


# **Get Vehicle Group by ID**
@app.route(url + "/vehicle-groups/get/<int:group_id>", methods=["GET"])
@swag_from(swagger_loc + "/vehicle_groups/get_by_id.yml")
@authorize(["subuser", "admin", "customeradmin"])
def get_vehicle_group(group_id, user_id, *args):
    try:
        group = VehicleGroups.query.get_or_404(group_id)
        group_data = {
            "id": group.id,
            "name": group.name,
            "description": group.description,
            "company_id": group.company_id,
            "created_on": group.created_on,
            "created_by": group.created_by,
            "modified_on": group.modified_on,
            "modified_by": group.modified_by
        }
        return jsonify(group_data), 200

    except Exception as e:
        logger.error(f"Error fetching vehicle group: {e}")
        return jsonify({"message": "Vehicle Group not found", "type": "failure"}), 404


# **Update Vehicle Group**
@app.route(url + "/vehicle-groups/update/<int:group_id>", methods=["PUT"])
@swag_from(swagger_loc + "/vehicle_groups/update.yml")
@authorize(["subuser", "admin", "customeradmin"])
def update_vehicle_group(group_id, user_id, *args):
    try:
        data = request.get_json()
        group = VehicleGroups.query.get_or_404(group_id)

        if not data.get("name"):
            return jsonify({"message": "Name is required"}), 400

        group.name = data.get("name", group.name)
        group.description = data.get("description", group.description)
        group.modified_by = user_id

        # If updating the company, check if the provided company exists
        new_company_id = data.get("company_id")
        if new_company_id:
            company = Company.query.get(new_company_id)
            if not company:
                return jsonify({"message": "Company not found", "type": "failure"}), 400
            group.company_id = new_company_id

        db.session.commit()
        logger.info(f"Vehicle Group updated: id={group.id}, by user_id={user_id}")

        return jsonify({
            "message": "Vehicle Group updated successfully",
            "id": group.id
        }), 200

    except Exception as e:
        logger.error(f"Error updating vehicle group: {e}")
        db.session.rollback()
        return jsonify({"message": "Something went wrong", "type": "failure"}), 500


# **Delete Vehicle Group**
@app.route(url + "/vehicle-groups/delete/<int:group_id>", methods=["DELETE"])
@swag_from(swagger_loc + "/vehicle_groups/delete.yml")
@authorize(["subuser", "admin", "customeradmin"])
def delete_vehicle_group(group_id, user_id, *args):
    try:
        group = VehicleGroups.query.get_or_404(group_id)
        db.session.delete(group)
        db.session.commit()
        logger.info(f"Vehicle Group deleted: id={group_id}, by user_id={user_id}")

        return jsonify({"message": "Vehicle Group deleted successfully"}), 200

    except Exception as e:
        logger.error(f"Error deleting vehicle group: {e}")
        db.session.rollback()
        return jsonify({"message": "Something went wrong", "type": "failure"}), 500
