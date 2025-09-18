from datetime import datetime, timezone

from flasgger import swag_from
from flask_jwt_extended import jwt_required,get_jwt_identity
from flask import jsonify ,request
from services.models.models import SpareReplacement
from services import db, app, logger
from utils.auth import authorize

swagger_loc=app.config['SWAGGER_LOC']
url=app.config['API_URL']
# Create SpareReplacement
@app.route(url+"/spare_replacement", methods=['POST'])
@swag_from(swagger_loc+"/spare_replacement/create_spare_replacement.yml")
@authorize(["subuser", "admin","customeradmin"])
def create_spare_replacement(user_id):
    try:
        data = request.get_json()
        new_spare = SpareReplacement(
            cost=data['cost'],
            reason=data['reason'],
            replaced_by=data.get('replaced_by'),
            vehicle_id=data['vehicle_id'],
            spares_inventory_depot_id=data['spares_inventory_depot_id']
        )
        db.session.add(new_spare)
        db.session.commit()
        logger.info(f"Geofence created: id={new_spare.replacement_id}, by user_id={user_id}")
        return jsonify(
            {"message": "Spare replacement created successfully", "replacement_id": new_spare.replacement_id}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"message": "Error creating spare replacement", "error": str(e)}), 400


# Update SpareReplacement
@app.route(url+"/spare_replacement/<int:replacement_id>", methods=['PUT'])
@swag_from(swagger_loc+"/spare_replacement/update_spare_replacement.yml")
@authorize(["subuser", "admin","customeradmin"])
def update_spare_replacement(replacement_id,user_id):
    try:
        data = request.get_json()
        spare = SpareReplacement.query.get(replacement_id)
        if not spare:
            return jsonify({"message": "Spare replacement not found"}), 404

        spare.cost = data.get('cost', spare.cost)
        spare.reason = data.get('reason', spare.reason)
        spare.replaced_by = data.get('replaced_by', spare.replaced_by)
        spare.vehicle_id = data.get('vehicle_id', spare.vehicle_id)
        spare.spares_inventory_depot_id = data.get('spares_inventory_depot_id', spare.spares_inventory_depot_id)
        spare.replaced_on = datetime.now(timezone.utc)

        db.session.commit()
        logger.info(f"Geofence created: id={spare.replacement_id}, by user_id={user_id}")
        return jsonify({"message": "Spare replacement updated successfully"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"message": "Error updating spare replacement", "error": str(e)}), 400


# Delete SpareReplacement
@app.route(url+"/spare_replacement/<int:replacement_id>", methods=['DELETE'])
@swag_from(swagger_loc+"/spare_replacement/delete_spare_replacement.yml")
@authorize(["subuser", "admin","customeradmin"])
def delete_spare_replacement(replacement_id,user_id):
    try:
        spare = SpareReplacement.query.get(replacement_id)
        if not spare:
            return jsonify({"message": "Spare replacement not found"}), 404

        db.session.delete(spare)
        db.session.commit()
        logger.info(f"Geofence created: id={spare.replacement_id}, by user_id={user_id}")
        return jsonify({"message": "Spare replacement deleted successfully"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"message": "Error deleting spare replacement", "error": str(e)}), 400


# Get SpareReplacement by ID
@app.route(url+"/spare_replacement/<int:replacement_id>", methods=['GET'])
@swag_from(swagger_loc+"/spare_replacement/getbyid_spare_replacement.yml")
@authorize(["subuser", "admin","customeradmin"])
def get_spare_replacement_by_id(replacement_id):
    spare = SpareReplacement.query.get(replacement_id)
    if not spare:
        return jsonify({"message": "Spare replacement not found"}), 404

    return jsonify({
        "replacement_id": spare.replacement_id,
        "cost": spare.cost,
        "reason": spare.reason,
        "replaced_on": spare.replaced_on,
        "replaced_by": spare.replaced_by,
        "vehicle_id": spare.vehicle_id,
        "spares_inventory_depot_id": spare.spares_inventory_depot_id
    }), 200


# Get all SpareReplacements
@app.route(url+"/spare_replacement", methods=['GET'])
@swag_from(swagger_loc+"/spare_replacement/getall_spare_replacement.yml")
@authorize(["subuser", "admin","customeradmin"])
def get_all_spare_replacements():
    spares = SpareReplacement.query.all()
    return jsonify([{
        "replacement_id": spare.replacement_id,
        "cost": spare.cost,
        "reason": spare.reason,
        "replaced_on": spare.replaced_on,
        "replaced_by": spare.replaced_by,
        "vehicle_id": spare.vehicle_id,
        "spares_inventory_depot_id": spare.spares_inventory_depot_id
    } for spare in spares]), 200
