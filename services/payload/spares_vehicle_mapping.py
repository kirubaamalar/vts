from datetime import datetime

from flasgger import swag_from
from flask_jwt_extended import jwt_required,get_jwt_identity

from services import app,db
from flask import request,jsonify
from services.models.models import  Vehicle, SparesVehicleMapping, Spares_Inventory_Depot
from services import logger


from services.payload.user import swagger_loc
from utils.auth import authorize


url=app.config['API_URL']
@app.route(url + "/spares_vehicle_mapping/create", methods=['POST'])
@swag_from(swagger_loc + "/spares_vehicle_mapping/create_mapping.yml")
@authorize(["subuser", "admin"])
def create_spares_vehicle_mapping(user_id):
    try:
        data = request.get_json()
        spare_id = data.get('spares_inventory_depot_spare_id')
        vehicle_id = data.get('vehicle_master_vehicle_id')
        installed_on = data.get('installed_on')
        status = data.get('status')

        # Check if Spare and Vehicle exist
        if not Spares_Inventory_Depot.query.get(spare_id):
            return jsonify({"type": "failure", "message": "Invalid Spare ID"}), 400
        if not Vehicle.query.get(vehicle_id):
            return jsonify({"type": "failure", "message": "Invalid Vehicle ID"}), 400

        new_mapping = SparesVehicleMapping(
            spares_inventory_depot_spare_id=spare_id,
            vehicle_master_vehicle_id=vehicle_id,
            installed_on=datetime.strptime(installed_on, "%Y-%m-%d %H:%M:%S") if installed_on else datetime.utcnow(),
            status=status
        )

        db.session.add(new_mapping)
        db.session.commit()

        logger.info(f"SparesVehicleMapping Created ID: {new_mapping.mapping_id} accessed_by: {user_id}")
        return jsonify({"type": "success", "message": "Spares Vehicle Mapping created successfully", "mapping_id": new_mapping.mapping_id}), 201

    except Exception as e:
        db.session.rollback()
        logger.error(f"Error creating SparesVehicleMapping: {str(e)}")
        return jsonify({"message": "Something Went Wrong!!!", "type": "failure"}), 400

@app.route(url + "/spares_vehicle_mapping/all", methods=['GET'])
@swag_from(swagger_loc + "/spares_vehicle_mapping/getall_mappings.yml")
@authorize(["subuser", "admin"])
def get_all_spares_vehicle_mappings(user_id):
    try:
        mappings = SparesVehicleMapping.query.all()
        mapping_list = []

        for mapping in mappings:
            mapping_data = {
                "mapping_id": mapping.mapping_id,
                "spares_inventory_depot_spare_id": mapping.spares_inventory_depot_spare_id,
                "vehicle_master_vehicle_id": mapping.vehicle_master_vehicle_id,
                "installed_on": mapping.installed_on.strftime("%Y-%m-%d %H:%M:%S") if mapping.installed_on else None,
                "status": mapping.status
            }
            mapping_list.append(mapping_data)

        return jsonify({"type": "success", "mappings": mapping_list}), 200

    except Exception as e:
        return jsonify({"message": "Something Went Wrong!!!", "type": "failure"}), 400


@app.route(url + "/spares_vehicle_mapping/getById/<int:mapping_id>", methods=['GET'])
@swag_from(swagger_loc + "/spares_vehicle_mapping/get_mapping_by_id.yml")
@authorize(["subuser", "admin"])
def get_spares_vehicle_mapping_by_id(user_id,mapping_id):
    try:
        mapping = SparesVehicleMapping.query.get(mapping_id)

        if not mapping:
            return jsonify({"message": "Mapping not found", "type": "failure"}), 404

        mapping_data = {
            "mapping_id": mapping.mapping_id,
            "spares_inventory_depot_spare_id": mapping.spares_inventory_depot_spare_id,
            "vehicle_master_vehicle_id": mapping.vehicle_master_vehicle_id,
            "installed_on": mapping.installed_on.strftime("%Y-%m-%d %H:%M:%S") if mapping.installed_on else None,
            "status": mapping.status
        }

        return jsonify({"type": "success", "mapping": mapping_data}), 200

    except Exception as e:
        return jsonify({"message": "Something Went Wrong!!!", "type": "failure"}), 500

@app.route(url + "/spares_vehicle_mapping/delete/<int:mapping_id>", methods=['DELETE'])
@swag_from(swagger_loc + "/spares_vehicle_mapping/delete_mapping.yml")
@authorize(["subuser", "admin"])
def delete_spares_vehicle_mapping(mapping_id, user_id):
    try:
        mapping = SparesVehicleMapping.query.get(mapping_id)

        if not mapping:
            return jsonify({"type": "failure", "message": "Mapping not found"}), 404

        db.session.delete(mapping)
        db.session.commit()
        logger.info(f"SparesVehicleMapping Deleted ID:{mapping.mapping_id} accessed_by:{user_id}")
        return jsonify({"type": "success", "message": "Spares Vehicle Mapping deleted successfully"}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({"message": "Something Went Wrong!!!", "type": "failure"}), 400


@app.route(url + "/spares_vehicle_mapping/update/<int:mapping_id>", methods=['PUT'])
@swag_from(swagger_loc + "/spares_vehicle_mapping/update_mapping.yml")
@authorize(["subuser", "admin"])
def update_spares_vehicle_mapping(user_id, mapping_id):
    try:
        data = request.get_json()
        mapping = SparesVehicleMapping.query.get(mapping_id)

        if not mapping:
            return jsonify({"type": "failure", "message": "Mapping not found"}), 404

        spares_inventory_depot_spare_id = data.get('spares_inventory_depot_spare_id', mapping.spares_inventory_depot_spare_id)
        vehicle_master_vehicle_id = data.get('vehicle_master_vehicle_id', mapping.vehicle_master_vehicle_id)
        installed_on = data.get('installed_on', mapping.installed_on.strftime('%Y-%m-%d %H:%M:%S') if mapping.installed_on else None)
        status = data.get('status', mapping.status)

        mapping.spares_inventory_depot_spare_id = spares_inventory_depot_spare_id
        mapping.vehicle_master_vehicle_id = vehicle_master_vehicle_id
        mapping.installed_on = datetime.strptime(installed_on, "%Y-%m-%d %H:%M:%S") if installed_on else datetime.utcnow()
        mapping.status = status

        db.session.commit()
        logger.info(f"SparesVehicleMapping Updated ID:{mapping.mapping_id} accessed_by:{user_id}")
        return jsonify({"type": "success", "message": "Spares Vehicle Mapping updated successfully", "mapping_id": mapping.mapping_id}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({"message": "Something Went Wrong!!!", "type": "failure"}), 400
