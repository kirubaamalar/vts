from datetime import datetime, timezone

from flask import request, jsonify
from flasgger import swag_from
from flask_jwt_extended import jwt_required,get_jwt_identity

from services.models.models import Location
from services import db, app, logger
from utils.auth import authorize

swagger_loc=app.config['SWAGGER_LOC']
url=app.config['API_URL']
# Create Location API
@app.route(url+"/location/create", methods=['POST'])
@swag_from(swagger_loc+"/location/create_location.yml")
@authorize(["subuser", "admin","customeradmin"])

def create_location(user_id):

    try:
        data = request.get_json()

        lat = data['lat']
        long = data['long']
        address = data.get('address')
        custom_labels = data.get('custom_labels')
        created_by = data.get('created_by')
        name=data.get('name')
        category=data.get('category')

        new_location = Location(
            lat=lat,
            long=long,
            address=address,
            custom_labels=custom_labels,
            created_by=created_by,
            name=name,
            category=category

        )

        db.session.add(new_location)
        db.session.commit()
        logger.info(f"Location created: id={new_location.location_id}, by user_id={user_id}")

        return jsonify({
            "type": "success",
            "message": "Location created successfully",
            "location_id": new_location.location_id
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"message": "Something went wrong", "type": "failure", "error": str(e)}), 400


@app.route(url+"/location/update/<int:location_id>", methods=['PUT'])
@swag_from(swagger_loc+"/location/update_location.yml")
@authorize(["subuser", "admin","customeradmin"])
def update_location(location_id,user_id):
    #current_user = get_jwt_identity()
    try:
        data = request.get_json()

        # Ensure 'modified_by' is provided
        if 'modified_by' not in data:
            return jsonify({"type": "failure", "message": "'modified_by' is required"}), 400

        location = Location.query.get(location_id)
        if not location:
            return jsonify({"type": "failure", "message": "Location not found"}), 404

        # Update fields if present in the request data
        location.lat = data.get('lat', location.lat)
        location.long = data.get('long', location.long)
        location.address = data.get('address', location.address)
        location.custom_labels = data.get('custom_labels', location.custom_labels)
        location.name=data.get('name',location.name)
        location.category=data.get('category',location.category)


        # Update modified fields
        location.modified_by = data['modified_by']  # This is now required
        location.modified_on = datetime.now(timezone.utc)  # Set to current timestamp

        db.session.commit()
        logger.info(f"Location updated: id={location.location_id}, by user_id={user_id}")

        return jsonify({
            "type": "success",
            "message": "Location updated successfully",
            "location_id": location.location_id
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"message": "Something went wrong", "type": "failure", "error": str(e)}), 400


# Get All Locations API
@app.route(url+"/location/all", methods=['GET'])
@swag_from(swagger_loc+"/location/getall_location.yml")
@authorize(["subuser", "admin","customeradmin"])
def get_all_locations():
    try:
        locations = Location.query.all()
        location_list = [
            {
                "location_id": loc.location_id,
                "lat": loc.lat,
                "long": loc.long,
                "address": loc.address,
                "custom_labels": loc.custom_labels,
                "created_on": loc.created_on,
                "created_by": loc.created_by,
                "modified_on": loc.modified_on,
                "modified_by": loc.modified_by,
                "name":loc.name,
                "category":loc.category
            } for loc in locations
        ]
        return jsonify({"type": "success", "locations": location_list}), 200
    except Exception as e:
        return jsonify({"message": "Something went wrong", "type": "failure", "error": str(e)}), 400


# Delete Location API
@app.route(url+"/location/delete/<int:location_id>", methods=['DELETE'])
@swag_from(swagger_loc+"/location/delete_location.yml")
@authorize(["subuser", "admin","customeradmin"])
def delete_location(location_id,user_id):

    try:
        location = Location.query.get(location_id)
        if not location:
            return jsonify({"type": "failure", "message": "Location not found"}), 404

        db.session.delete(location)
        db.session.commit()
        logger.info(f"Location deleted: id={location_id}, by user_id={user_id}")

        return jsonify({"type": "success", "message": "Location deleted successfully"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"message": "Something went wrong", "type": "failure", "error": str(e)}), 400

@app.route(url+"/location/filter", methods=['GET'])
@swag_from(swagger_loc+"/location/filter_location.yml")
@authorize(["subuser", "admin","customeradmin"])
def filter_locations():
    try:
        name = request.args.get('name')
        category = request.args.get('category')

        query = Location.query

        if name:
            query = query.filter(Location.name.ilike(f"%{name}%"))
        if category:
            query = query.filter(Location.category.ilike(f"%{category}%"))

        locations = query.all()

        result = [
            {
                "location_id": loc.location_id,
                "name": loc.name,
                "category": loc.category,
                "lat": loc.lat,
                "long": loc.long,
                "address": loc.address,
                "custom_labels": loc.custom_labels,
                "created_by": loc.created_by
            }
            for loc in locations
        ]

        return jsonify({
            "type": "success",
            "message": "Locations fetched successfully",
            "locations": result
        }), 200

    except Exception as e:
        return jsonify({"message": "Something went wrong", "type": "failure", "error": str(e)}), 400
