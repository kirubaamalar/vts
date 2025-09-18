from flask import request, jsonify
from flasgger import swag_from
from flask_jwt_extended import jwt_required,get_jwt_identity

from services.models.models import Permit
from services import db, app ,logger
from utils.auth import authorize

swagger_loc=app.config['SWAGGER_LOC']
url=app.config['API_URL']
@app.route(url+"/permit/create", methods=['POST'])
@swag_from(swagger_loc+"/permit/permit_create.yml")
@authorize(["subuser", "admin","customeradmin"])

def create_permit(user_id):

    try:
        data = request.get_json()

        # Extract permit_name, default to None if not provided
        permit_name = data.get('permit_name')

        # Create a new Permit instance
        new_permit = Permit(permit_name=permit_name)

        # Save to DB
        db.session.add(new_permit)
        db.session.commit()
        logger.info(f"Permit created: id={new_permit.permit_id}, by user_id={user_id}")

        return jsonify({
            "type": "success",
            "message": "Permit created successfully",
            "permit_id": new_permit.permit_id
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({
            "type": "failure",
            "message": "Something went wrong",
            "error": str(e)
        }), 400


@app.route(url+"/permit/update/<int:permit_id>", methods=['PUT'])
@swag_from(swagger_loc+"/permit/permit_update.yml")
@authorize(["subuser", "admin","customeradmin"])
def update_permit(permit_id,user_id):

    try:
        data = request.get_json()

        # Fetch permit by ID
        permit = Permit.query.get(permit_id)
        if not permit:
            return jsonify({"type": "failure", "message": "Permit not found"}), 404

        # Update permit_name if provided
        permit.permit_name = data.get('permit_name', permit.permit_name)

        # Commit changes to the database
        db.session.commit()
        logger.info(f"Permit updated: id={permit.permit_id}, by user_id={user_id}")

        return jsonify({
            "type": "success",
            "message": "Permit updated successfully",
            "permit_id": permit.permit_id
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({
            "type": "failure",
            "message": "Something went wrong",
            "error": str(e)
        }), 400

@app.route(url+"/permit/delete/<int:permit_id>", methods=['DELETE'])
@swag_from(swagger_loc+"/permit/permit_delete.yml")
@authorize(["subuser", "admin","customeradmin"])
def delete_permit(permit_id,user_id):

    try:
        # Fetch permit by ID
        permit = Permit.query.get(permit_id)
        if not permit:
            return jsonify({"type": "failure", "message": "Permit not found"}), 404

        # Delete permit
        db.session.delete(permit)
        db.session.commit()
        logger.info(f"Permit deleted: id={permit_id}, by user_id={user_id}")

        return jsonify({
            "type": "success",
            "message": "Permit deleted successfully"
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({
            "type": "failure",
            "message": "Something went wrong",
            "error": str(e)
        }), 400

@app.route(url+"/permit/all", methods=['GET'])
@swag_from(swagger_loc+"/permit/permit_getall.yml")
@authorize(["subuser", "admin","customeradmin"])
def get_all_permits():
    try:
        permits = Permit.query.all()
        permit_list = [
            {
                "permit_id": permit.permit_id,
                "permit_name": permit.permit_name
            } for permit in permits
        ]

        return jsonify({
            "type": "success",
            "permits": permit_list
        }), 200
    except Exception as e:
        return jsonify({
            "type": "failure",
            "message": "Something went wrong",
            "error": str(e)
        }), 400