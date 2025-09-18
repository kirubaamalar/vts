from datetime import datetime
from flasgger import swag_from
from services import app,db
from flask import request,jsonify
from services.models.models import  Route
from services import logger
from services.payload.user import swagger_loc
from utils.auth import authorize
import base64
import json

# Convert JSON to Base64
def encode_json_to_base64(json_data):
    """ Convert JSON to Base64 String """
    json_string = json.dumps(json_data)
    return base64.b64encode(json_string.encode()).decode()


def decode_checkpoints(encoded_checkpoints):
    if encoded_checkpoints:  # Ensure it's not None
        decoded_data = json.loads(base64.b64decode(encoded_checkpoints).decode())
        return decoded_data if isinstance(decoded_data, list) else decoded_data.get("checkpoints", [])
    return []  # Return an empty list if encoded_checkpoints is None


def decode_routepath(encoded_routepath):
    if encoded_routepath:  # Ensure it's not None
        decoded_data = json.loads(base64.b64decode(encoded_routepath).decode())
        return decoded_data if isinstance(decoded_data, list) else decoded_data.get("route_path", [])
    return []  # Return an empty list if encoded_routepath is None

url=app.config['API_URL']
@app.route(url+"/route/create", methods=['POST'])
@swag_from(swagger_loc + "/routes/create_route.yml")
@authorize(["subuser", "admin"])
def create_route(user_id):
    try:
        data = request.get_json()
        route_name = data.get('route_name')
        start_location = data.get('start_location')
        end_location = data.get('end_location')
        checkpoints = data.get('checkpoints')
        route_path = data.get('route_path')
        distance = data.get('distance')
        estimatedTime = data.get('estimatedTime')

        if Route.query.filter_by(route_name=route_name).first():
            return jsonify({"type": "failure", "message": "Route name already exists"}), 409

        # Convert checkpoints and route path to Base64 before saving
        encoded_checkpoints = encode_json_to_base64({"checkpoints": checkpoints})
        encoded_route_path =  encode_json_to_base64({"route_path": route_path})
        new_route = Route(
            route_name=route_name,
            start_location=start_location,
            end_location=end_location,
            checkpoints=encoded_checkpoints,
            route_path=encoded_route_path,
            created_on=datetime.utcnow(),
            created_by=user_id,
            distance=distance,
            estimatedTime=estimatedTime
        )

        db.session.add(new_route)
        db.session.commit()
        logger.info(f"Route Created ID:{new_route.route_id} accessed_by:{user_id}")

        return jsonify({"type": "success", "message": "Route created successfully", "route_id": new_route.route_id}), 201

    except Exception as e:
        db.session.rollback()
        logger.error(f"Error creating route: {str(e)}")
        return jsonify({"message": "Something went wrong!", "type": "failure"}), 400

@app.route(url+"/route/all", methods=['GET'])
@swag_from(swagger_loc + "/routes/getall_route.yml")
@authorize(["subuser", "admin"])
def get_all_routes(user_id):
    try:
        routes = Route.query.all()
        route_list = []

        for route in routes:
            route_data = {
                'route_id': route.route_id,
                'route_name': route.route_name,
                'start_location': route.start_location,
                'end_location': route.end_location,
                'checkpoints': decode_checkpoints(route.checkpoints),  # Decode Base64 to JSON
                'route_path':decode_routepath(route.route_path), #Decode Base64 to JSON
                'created_on': route.created_on,
                'created_by': route.created_by,
                'distance' :route.distance,
                'estimatedTime' : route.estimatedTime
            }
            route_list.append(route_data)

        return jsonify({"type": "success", "routes": route_list}), 200

    except Exception as e:
        print(e)
        return jsonify({"message": "Something Went Wrong!!!", "type": "failure"}), 400


@app.route(url+"/route/getById/<int:route_id>", methods=['GET'])
@swag_from(swagger_loc + "/routes/get_route_by_id.yml")
@authorize(["subuser", "admin"])
def get_route_by_id(user_id,route_id):
    try:
        route = Route.query.get(route_id)  # Retrieve the route by its ID

        if route is None:
            return jsonify({"message": "Route not found", "type": "failure"}), 404

        route_data = {
            'route_id': route.route_id,
            'route_name': route.route_name,
            'start_location': route.start_location,
            'end_location': route.end_location,
            'checkpoints': decode_checkpoints(route.checkpoints),  # Decode Base64 to JSON
            'route_path':decode_routepath(route.route_path), #Decode Base64 to JSON
            'created_on': route.created_on,
            'created_by': route.created_by,
            'distance': route.distance,
            'estimatedTime': route.estimatedTime
        }

        return jsonify({"type": "success", "route": route_data}), 200

    except Exception as e:
        return jsonify({"message": "Something Went Wrong!!!", "type": "failure"}), 400


@app.route(url+"/route/update/<int:route_id>", methods=['PUT'])
@swag_from(swagger_loc + "/routes/update_route.yml")
@authorize(["subuser", "admin"])
def update_route(route_id,user_id):
    try:
        route = Route.query.get(route_id)
        if not route:
            return jsonify({"type": "failure", "message": "Route not found"}), 404

        data = request.get_json()

        route_name = data.get('route_name')  # Required
        start_location = data.get('start_location')  # Optional
        end_location = data.get('end_location')  # Optional
        checkpoints = data.get('checkpoints')  # Optional
        route_path = data.get('route_path')  # Optional

        # Check for existing route name (if changed)
        if route_name and route_name != route.route_name:
            if Route.query.filter(Route.route_name == route_name, Route.route_id != route_id).first():
                return jsonify({"type": "failure", "message": "Route name already exists"}), 409
            route.route_name = route_name

        # Update optional fields
        if start_location:
            route.start_location = start_location
        if end_location:
            route.end_location = end_location
        if checkpoints:
            route.checkpoints = encode_json_to_base64(checkpoints)  # Convert to Base64 before storing
        if route_path:
            route.route_path = encode_json_to_base64(route_path) # Convert to Base64 before storing

        # Update modified fields
        route.modified_on = datetime.utcnow()
        route.modified_by = user_id
        db.session.commit()

        logger.info(f"Route Updated ID:{route.route_id} accessed_by:{user_id}")
        return jsonify({"type": "success", "message": "Route updated successfully"}), 200

    except Exception as e:
        db.session.rollback()
        logger.error(f"Error updating route: {str(e)}")
        return jsonify({"message": "Something went wrong!", "type": "failure"}), 500


@app.route(url+"/route/delete/<int:route_id>", methods=['DELETE'])
@swag_from(swagger_loc + "/routes/delete_route.yml")
@authorize(["subuser", "admin"])
def delete_route(route_id,user_id):
    try:
        # Fetch the route to be deleted
        route_to_delete = Route.query.filter_by(route_id=route_id).first()

        if not route_to_delete:
            return jsonify({"type": "failure", "message": "Route not found"}), 404

        # Optionally, check if the user is allowed to delete this route
        if route_to_delete.created_by != user_id:
            return jsonify({"type": "failure", "message": "You do not have permission to delete this route"}), 403

        # Delete the route
        db.session.delete(route_to_delete)
        db.session.commit()
        logger.info(f"Route Deleted ID:{route_id} accessed_by:{user_id}")

        return jsonify({"type": "success", "message": "Route deleted successfully"}), 200

    except Exception as e:
        db.session.rollback()
        logger.error(f"Error deleting route: {str(e)}")
        return jsonify({"message": "Something went wrong!", "type": "failure"}), 400
