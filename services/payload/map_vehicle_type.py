from flask import request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from flasgger import swag_from
from mistune.plugins.ruby import parse_ruby

from services import app, db, logger
from services.models.models import Role, Rc, Fc,VehicleType,MapVehicleType
from services.payload.user import swagger_loc
from utils.auth import authorize
url=app.config['API_URL']
@app.route(url+"/map_vehicle_type/create_map_vehicle_type", methods=["POST"])
@swag_from(swagger_loc + "/map_vehicle_type/create_map_vehicle.yml")
@authorize(["subuser", "admin"])
def create_map_vehicle_type(user_id,*args):
    data = request.get_json()

    new_map_vehicle = MapVehicleType(
        company_id=data['company_id'],
        vehicle_type_id=data['vehicle_type_id'],
        speed_limit=data['speed_limit']
    )

    db.session.add(new_map_vehicle)
    db.session.commit()
    logger.info(f"MapVehicleType created: id={new_map_vehicle.id}, by user_id={user_id}")

    return jsonify({"message": "MapVehicleType created successfully", "id": new_map_vehicle.id}), 201

@app.route(url+"/map_vehicle_type/get_all", methods=["GET"])
@swag_from(swagger_loc + "/map_vehicle_type/get_all.yml")
#@authorize(["subuser", "admin"])
def get_all_map_vehicle_types():
    map_vehicles = MapVehicleType.query.all()
    return jsonify([{
        "id": mv.id,
        "company_id": mv.company_id,
        "vehicle_type_id": mv.vehicle_type_id,
        "speed_limit": mv.speed_limit
    } for mv in map_vehicles]), 200

@app.route(url+"/map_vehicle_type/get_by_id/<int:id>", methods=["GET"])
@swag_from(swagger_loc + "/map_vehicle_type/get_by_id.yml")
@authorize(["subuser", "admin"])

def get_map_vehicle_type(id,user_id,*args):
    map_vehicle = MapVehicleType.query.get(id)
    if not map_vehicle:
        return jsonify({"message": "MapVehicleType not found"}), 404
    return jsonify({
        "id": map_vehicle.id,
        "company_id": map_vehicle.company_id,
        "vehicle_type_id": map_vehicle.vehicle_type_id,
        "speed_limit": map_vehicle.speed_limit
    }), 200


@app.route(url+"/map_vehicle_type/update_by_id/<int:id>", methods=["PUT"])
@swag_from(swagger_loc + "/map_vehicle_type/update_map_vehicle.yml")
@authorize(["subuser", "admin"])
def update_map_vehicle_type(id, user_id, *args):
    data = request.json
    map_vehicle = MapVehicleType.query.get(id)
    if not map_vehicle:
        return jsonify({"message": "MapVehicleType not found"}), 404

    map_vehicle.company_id = data.get('company_id', map_vehicle.company_id)
    map_vehicle.vehicle_type_id = data.get('vehicle_type_id', map_vehicle.id)
    map_vehicle.speed_limit = data.get('speed_limit', map_vehicle.speed_limit)

    db.session.commit()
    logger.info(f"MapVehicleType updated: id={map_vehicle.id}, by user_id={user_id}")

    return jsonify({"message": "MapVehicleType updated successfully", "id": id}), 200


@app.route(url+"/map_vehicle_type/delete_by_id/<int:id>", methods=["DELETE"])
@swag_from(swagger_loc + "/map_vehicle_type/delete_map_vehicle.yml")
@authorize(["subuser", "admin"])
def delete_map_vehicle_type(id, user_id):
    map_vehicle = MapVehicleType.query.get(id)
    if not map_vehicle:
        return jsonify({"message": "MapVehicleType not found"}), 404

    db.session.delete(map_vehicle)
    db.session.commit()
    logger.info(f"MapVehicleType Deleted: id={map_vehicle.id}, by user_id={user_id}")

    return jsonify({"message": "MapVehicleType deleted successfully"}), 200

