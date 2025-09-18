from flask import request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from flasgger import swag_from
from mistune.plugins.ruby import parse_ruby

from services import app, db, logger
from services.models.models import VehicleType
from services.payload.user import swagger_loc
from utils.auth import authorize

url=app.config['API_URL']
# Create VehicleType record
@app.route(url+"/vehicle_type/create_vehicle_type", methods=["POST"])
@swag_from(swagger_loc +"/vehicle_type/create_vehicle_type.yml")
@authorize(["subuser", "admin"])

def create_vehicle_type(user_id,*args):
    data = request.get_json()


    new_vehicle = VehicleType(name=data['name'])
    db.session.add(new_vehicle)
    db.session.commit()
    logger.info(f"vehicle_type created: id={new_vehicle.id}, by user_id={user_id}")

    return jsonify({"message": "VehicleType created successfully", "id": new_vehicle.id}), 201


# Get all VehicleType records
@app.route("/vehicle_type/get_all", methods=["GET"])
@swag_from(swagger_loc +"/vehicle_type/get_all_vehicletype.yml")
def get_all_vehicle_types():
    vehicles = VehicleType.query.all()
    return jsonify([{ "id": v.id, "name": v.name } for v in vehicles]), 200

# Get VehicleType by ID
@app.route(url+"/tracking/vehicle_type/get_by_id/<int:id>", methods=["GET"])
@swag_from(swagger_loc +"/vehicle_type/get_by_id.yml")
def get_vehicle_type(id):
    vehicle = VehicleType.query.get(id)
    if not vehicle:
        return jsonify({"message": "VehicleType not found"}), 404
    return jsonify({"id": vehicle.id, "name": vehicle.name}), 200

# Update VehicleType record
@app.route(url+"/vehicle_type/update_by_id/<int:id>", methods=["PUT"])
@swag_from(swagger_loc +"/vehicle_type/update_vehicle_type.yml")
@authorize(["subuser", "admin"])

def update_vehicle_type(id,user_id):
    data=request.get_json()
    print(user_id)
    vehicle = VehicleType.query.get(id)
    if not vehicle:
        return jsonify({"message": "VehicleType not found"}), 404
    vehicle.name = data.get('name', vehicle.name)
    db.session.commit()
    logger.info(f"vehicle_type updated: id={vehicle.id}, by user_id={user_id}")

    return jsonify({"message": "VehicleType updated successfully", "id": id}), 200

# Delete VehicleType record
@app.route(url+"/vehicle_type/delete_by_id/<int:id>", methods=["DELETE"])
@swag_from(swagger_loc +"/vehicle_type/delete_vehicle_type.yml")
@authorize(["subuser", "admin"])

def delete_vehicle_type(id,user_id):

    vehicle = VehicleType.query.get(id)
    if not vehicle:
        return jsonify({"message": "VehicleType not found"}), 404
    db.session.delete(vehicle)
    db.session.commit()
    logger.info(f"vehicle_type Deleted: id={vehicle.id}, by user_id={user_id}")

    return jsonify({"message": "VehicleType deleted successfully"}), 200
