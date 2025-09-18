


from datetime import timedelta, datetime
from flask import request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from flasgger import swag_from
from mistune.plugins.ruby import parse_ruby

from services import app, db, logger
from services.models.models import Role, Rc, Fc, Insurance
from services.payload.user import swagger_loc
from utils.auth import authorize


# Create an insurance record
url=app.config['API_URL']
@app.route(url+"/insurance/create_insurance", methods=["POST"])
@swag_from(swagger_loc + "/insurance/create_insurance.yml")
@authorize(["subuser", "admin"])
def create_insurance(user_id,*args):

    data = request.json
    new_insurance = Insurance(
        insurance_id=data['insurance_id'],
        registration_date=data.get('registration_date'),
        expire_date=data.get('expire_date'),
        vehicle_id=data.get('vehicle_id'),
        created_by=data.get('created_by'),
        modified_by=data.get('modified_by'),
        file_path=data.get('file_path')
    )
    db.session.add(new_insurance)
    db.session.commit()
    logger.info(f"insurance created: id={new_insurance.id}, by user_id={user_id}")

    return jsonify({"message": "Insurance created successfully", "id": new_insurance.id}), 201


# Get all insurance records
@app.route(url+"/insurance/getall_insurance", methods=["GET"])
@swag_from(swagger_loc + "/insurance/getall_insurance.yml")
@authorize(["subuser", "admin"])
def get_all_insurances():
    insurance_list = Insurance.query.all()
    return jsonify([{
        "id": insurance.id,
        "insurance_id": insurance.insurance_id,
        "registration_date": insurance.registration_date,
        "expire_date": insurance.expire_date,
        "vehicle_id": insurance.vehicle_id,
        "created_on": insurance.created_on,
        "created_by": insurance.created_by,
        "modified_on": insurance.modified_on,
        "modified_by": insurance.modified_by,
        "file_path": insurance.file_path
    } for insurance in insurance_list]), 200


# Get insurance by ID
@app.route(url+"/insurance/getby_insuranceId/<int:id>", methods=["GET"])
@swag_from(swagger_loc + "/insurance/getby_insid.yml")
@authorize(["subuser", "admin"])
def get_insurance_by_id(id):
    insurance = Insurance.query.get(id)

    if not insurance:
        return jsonify({"message": "Insurance not found"}), 404

    return jsonify({
        "id": insurance.id,
        "insurance_id": insurance.insurance_id,
        "registration_date": insurance.registration_date,
        "expire_date": insurance.expire_date,
        "vehicle_id": insurance.vehicle_id,
        "created_on": insurance.created_on,
        "created_by": insurance.created_by,
        "modified_on": insurance.modified_on,
        "modified_by": insurance.modified_by,
        "file_path": insurance.file_path
    }), 200


# Update an existing insurance record
@app.route(url+"/insurance/update_insurance/<int:id>", methods=["PUT"])
@swag_from(swagger_loc + "/insurance/update_insurance.yml")
@authorize(["subuser", "admin"])
def update_insurance(id,user_id,*args):
    current_user = get_jwt_identity()  # Extract user ID from JWT

    data = request.json
    insurance = Insurance.query.get(id)

    if not insurance:
        return jsonify({"message": "Insurance not found"}), 404

    insurance.insurance_id = data.get('insurance_id', insurance.insurance_id)
    insurance.registration_date = data.get('registration_date', insurance.registration_date)
    insurance.expire_date = data.get('expire_date', insurance.expire_date)
    insurance.vehicle_id = data.get('vehicle_id', insurance.vehicle_id)
    insurance.modified_by = data.get('modified_by', insurance.modified_by)
    insurance.file_path = data.get('file_path', insurance.file_path)

    db.session.commit()
    logger.info(f"insurance updated: id={insurance.id}, by user_id={current_user}")

    return jsonify({"message": "Insurance updated successfully","id":id }), 200


# Delete an insurance record
@app.route(url+"/insurance/<int:id>", methods=["DELETE"])
@swag_from(swagger_loc + "/insurance/del_insurance.yml")
@authorize(["subuser", "admin"])
def delete_insurance(id,user_id,*args):

    insurance = Insurance.query.get(id)

    if not insurance:
        return jsonify({"message": "Insurance not found"}), 404

    db.session.delete(insurance)
    db.session.commit()
    logger.info(f"insurance deleted: id={insurance.id}, by user_id={user_id}")

    return jsonify({"message": "Insurance deleted successfully","id":id }), 200
