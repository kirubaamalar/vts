from datetime import datetime, timezone

from flask import request, jsonify
from flasgger import swag_from
from flask_jwt_extended import jwt_required,get_jwt_identity

from services.models.models import  Geofence
from services import db, app, logger
from utils.auth import authorize

swagger_loc=app.config['SWAGGER_LOC']
url=app.config['API_URL']
@app.route(url+"/geofence/create", methods=['POST'])
@swag_from(swagger_loc+"/geofence/create_geofence.yml")
@authorize(["subuser", "admin","customeradmin"])

def create_geofence(user_id):

    try:
        data = request.get_json()

        geofence_type = data.get('geofence_type')
        lat = data.get('lat')
        long = data.get('long')
        radius = data.get('radius')
        coordinates = data.get('coordinates')
        created_by = data.get('created_by')

        # Validate required fields
        if not geofence_type:
            return jsonify({"type": "failure", "message": "'geofence_type' is required"}), 400
        if geofence_type not in ["Circular", "Polygon"]:
            return jsonify({"type": "failure", "message": "Invalid 'geofence_type'. Must be 'Circular' or 'Polygon'"}), 400
        if geofence_type == "Circular" and (lat is None or long is None or radius is None):
            return jsonify({"type": "failure", "message": "'lat', 'long', and 'radius' are required for Circular geofence"}), 400
        if geofence_type == "Polygon" and not coordinates:
            return jsonify({"type": "failure", "message": "'coordinates' are required for Polygon geofence"}), 400

        new_geofence = Geofence(
            geofence_type=geofence_type,
            lat=lat,
            long=long,
            radius=radius,
            coordinates=coordinates,
            created_by=created_by
        )

        db.session.add(new_geofence)
        db.session.commit()
        logger.info(f"Geofence created: id={new_geofence.geofence_id}, by user_id={user_id}")

        return jsonify({
            "type": "success",
            "message": "Geofence created successfully",
            "geofence_id": new_geofence.geofence_id
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"message": "Something went wrong", "type": "failure", "error": str(e)}), 400


@app.route(url+"/geofence/update/<int:geofence_id>", methods=['PUT'])
@swag_from(swagger_loc+"/geofence/update_geofence.yml")
@authorize(["subuser", "admin","customeradmin"])
def update_geofence(geofence_id,user_id):

    try:
        data = request.get_json()
        print("Received Data:", data)  # Debugging

        # Ensure 'modified_by' is provided
        if 'modified_by' not in data:
            return jsonify({"type": "failure", "message": "'modified_by' is required"}), 400

        geofence = Geofence.query.get(geofence_id)
        print("Geofence Found:", geofence)  # Debugging

        if not geofence:
            return jsonify({"type": "failure", "message": "Geofence not found"}), 404

        # Update fields if present in the request data
        geofence.geofence_type = data.get('geofence_type', geofence.geofence_type)
        geofence.lat = data.get('lat', geofence.lat)
        geofence.long = data.get('long', geofence.long)
        geofence.radius = data.get('radius', geofence.radius)
        geofence.coordinates = data.get('coordinates', geofence.coordinates)

        # Update modified fields safely
        geofence.modified_by = data.get('modified_by', geofence.modified_by)
        geofence.modified_on = datetime.now(timezone.utc)

        db.session.commit()
        logger.info(f"Geofence updated: id={geofence.geofence_id}, by user_id={user_id}")

        return jsonify({
            "type": "success",
            "message": "Geofence updated successfully",
            "geofence_id": geofence.geofence_id
        }), 200
    except Exception as e:
        db.session.rollback()
        print("Error:", e)  # Debugging
        return jsonify({"message": "Something went wrong", "type": "failure", "error": str(e)}), 400

@app.route(url+"/geofence/delete/<int:geofence_id>", methods=['DELETE'])
@swag_from(swagger_loc+"/geofence/delete_geofence.yml")
@authorize(["subuser", "admin","customeradmin"])

def delete_geofence(geofence_id,user_id):

    try:
        geofence = Geofence.query.get(geofence_id)
        if not geofence:
            return jsonify({"type": "failure", "message": "Geofence not found"}), 404

        db.session.delete(geofence)
        db.session.commit()

        logger.info(f"Geofence deleted: id={geofence_id}, by user_id={user_id}")

        return jsonify({
            "type": "success",
            "message": "Geofence deleted successfully"
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"message": "Something went wrong", "type": "failure", "error": str(e)}), 400

@app.route(url+"/geofence/all", methods=['GET'])
@swag_from(swagger_loc+"/geofence/getall_geofence.yml")
@authorize(["subuser", "admin","customeradmin"])

def get_all_geofences():
    try:
        geofences = Geofence.query.all()
        geofence_list = [{
            "geofence_id": g.geofence_id,
            "geofence_type": g.geofence_type,
            "lat": g.lat,
            "long": g.long,
            "radius": g.radius,
            "coordinates": g.coordinates,
            "created_on": g.created_on,
            "created_by": g.created_by,
            "modified_on": g.modified_on,
            "modified_by": g.modified_by
        } for g in geofences]

        return jsonify({
            "type": "success",
            "message": "Geofences retrieved successfully",
            "geofences": geofence_list
        }), 200
    except Exception as e:
        return jsonify({"message": "Something went wrong", "type": "failure", "error": str(e)}), 400