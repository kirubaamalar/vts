from datetime import datetime

from flasgger import swag_from
from flask_jwt_extended import jwt_required,get_jwt_identity

from services import app,db
from flask import request,jsonify
from services.models.models import User, Role, Permission, Role_Permission, Company, Vehicle, TrackingData, Route,VehicleRoute,DriverDetails
from services import logger


from services.payload.user import swagger_loc
from utils.auth import authorize

url = app.config['API_URL']

@app.route(url + "/vehicle-route/create", methods=['POST'])
@swag_from(swagger_loc + "/vehicle_routes/create_vehicle_route.yml")
@authorize(["subuser", "admin"])
def create_vehicle_route(user_id):
    try:
        data = request.get_json()

        vehicle_number = data.get('vehicle_number')
        route_name = data.get('route_name')
        driver_name = data.get('driver_name')

        if not vehicle_number or not route_name or not driver_name:
            return jsonify({"type": "failure", "message": "vehicle_number, route_name, and driver_name are required"}), 400

        # Fetch vehicle_id from Vehicle table
        vehicle = Vehicle.query.filter_by(vehicle_number=vehicle_number).first()
        if not vehicle:
            return jsonify({"type": "failure", "message": "Invalid vehicle number"}), 404

        # Fetch route_id from Route table
        route = Route.query.filter_by(route_name=route_name).first()
        if not route:
            return jsonify({"type": "failure", "message": "Invalid route name"}), 404

        # Fetch driver_id from DriverDetails table
        driver_details = DriverDetails.query.filter_by(driver_name=driver_name).first()
        if not driver_details:
            return jsonify({"type": "failure", "message": "Invalid driver name"}), 404

        vehicle_id = vehicle.vehicle_id
        route_id = route.route_id
        driver_id = driver_details.driver_id

        # Check for existing assignment
       # existing_route = VehicleRoute.query.filter_by(vehicle_id=vehicle_id, route_id=route_id).first()
        #if existing_route:
         #   return jsonify({"type": "failure", "message": "Vehicle is already assigned to this route"}), 409

        # Create new vehicle route entry
        new_vehicle_route = VehicleRoute(
            vehicle_id=vehicle_id,
            route_id=route_id,
            driver_id=driver_id,
            created_on=datetime.utcnow(),
            created_by=user_id
        )

        db.session.add(new_vehicle_route)
        db.session.commit()
        logger.info(f"Vehicle Route Created ID:{new_vehicle_route.id} accessed_by:{user_id}")

        return jsonify({"type": "success", "message": "Vehicle route assigned successfully", "id": new_vehicle_route.id}), 201

    except Exception as e:
        print(e)
        db.session.rollback()
        logger.error(f"Exception: {str(e)}", exc_info=True)
        return jsonify({"message": f"Internal Server Error: {str(e)}", "type": "failure"}), 500


@app.route(url+"/vehicle-route/all", methods=['GET'])
@swag_from(swagger_loc + "/vehicle_routes/get_all_vehicle_routes.yml")
@authorize(["subuser", "admin"])
def get_all_vehicle_routes(user_id):
    try:
        vehicle_routes = VehicleRoute.query.all()
        vehicle_route_list = []

        for vr in vehicle_routes:
            vehicle_route_data = {
                'id': vr.id,
                'vehicle_name': vr.vehicle_id,
                'route_name': vr.route_id,
                'driver_name': vr.route_id,
                'assigned_time': vr.assigned_time,
                'created_on': vr.created_on,
                'created_by': vr.created_by,
                'modified_on': vr.modified_on,
                'modified_by': vr.modified_by
            }
            vehicle_route_list.append(vehicle_route_data)

        return jsonify({"type": "success", "vehicle_routes": vehicle_route_list}), 200

    except Exception as e:
        return jsonify({"message": "Something Went Wrong!!!", "type": "failure"}), 400


@app.route(url+"/vehicle-route/getById/<int:id>", methods=['GET'])
@swag_from(swagger_loc + "/vehicle_routes/get_vehicle_route_by_id.yml")
@authorize(["subuser", "admin"])
def get_vehicle_route_by_id(id,user_id):
    try:
        vehicle_route = VehicleRoute.query.get(id)

        if vehicle_route is None:
            return jsonify({"message": "Vehicle Route not found", "type": "failure"}), 404

        vehicle_route_data = {
            'id': vehicle_route.id,
            'vehicle_id': vehicle_route.vehicle_id,
            'route_id': vehicle_route.route_id,
            'assigned_time': vehicle_route.assigned_time,
            'created_on': vehicle_route.created_on,
            'created_by': vehicle_route.created_by,
            'modified_on': vehicle_route.modified_on,
            'modified_by': vehicle_route.modified_by
        }

        return jsonify({"type": "success", "vehicle_route": vehicle_route_data}), 200

    except Exception as e:
        return jsonify({"message": "Something Went Wrong!!!", "type": "failure"}), 400


@app.route(url+"/vehicle-route/update/<int:id>", methods=['PUT'])
@swag_from(swagger_loc + "/vehicle_routes/update_vehicle_route.yml")
@authorize(["subuser", "admin"])
def update_vehicle_route(id,user_id):
    try:
        data = request.get_json()

        vehicle_route = VehicleRoute.query.get(id)
        if not vehicle_route:
            return jsonify({"type": "failure", "message": "Vehicle route assignment not found"}), 404

        new_vehicle_id = data.get('vehicle_id', vehicle_route.vehicle_id)
        new_route_id = data.get('route_id', vehicle_route.route_id)

        # Check for duplicate assignment
        if VehicleRoute.query.filter(
            VehicleRoute.vehicle_id == new_vehicle_id,
            VehicleRoute.route_id == new_route_id,
            VehicleRoute.id != id
        ).first():
            return jsonify({"type": "failure", "message": "Vehicle is already assigned to this route"}), 409

        vehicle_route.vehicle_id = new_vehicle_id
        vehicle_route.route_id = new_route_id
        vehicle_route.modified_on = datetime.utcnow()
        vehicle_route.modified_by = user_id

        db.session.commit()
        logger.info(f"Vehicle Route Updated ID:{vehicle_route.id} accessed_by:{user_id}")

        return jsonify({"type": "success", "message": "Vehicle route updated successfully", "id": vehicle_route.id}), 200

    except Exception as e:
        db.session.rollback()
        logger.error(f"Error updating vehicle route: {str(e)}")
        return jsonify({"message": "Something went wrong!", "type": "failure"}), 400

@app.route(url+"/vehicle-route/delete/<int:vehicle_route_id>", methods=['DELETE'])
@swag_from(swagger_loc + "/vehicle_routes/delete_vehicle_route.yml")
@authorize(["subuser", "admin"])
def delete_vehicle_route(vehicle_route_id,user_id):
    try:
        vehicle_route = VehicleRoute.query.get(vehicle_route_id)

        if not vehicle_route:
            return jsonify({"type": "failure", "message": "Vehicle route assignment not found"}), 404

        db.session.delete(vehicle_route)
        db.session.commit()
        logger.info(f"Vehicle Route Deleted ID:{vehicle_route.id} accessed_by:{user_id}")

        return jsonify({"type": "success", "message": "Vehicle route deleted successfully"}), 200

    except Exception as e:
        db.session.rollback()
        logger.error(f"Error deleting vehicle route: {str(e)}")
        return jsonify({"message": "Something went wrong!", "type": "failure"}), 400


