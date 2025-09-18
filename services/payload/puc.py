


from datetime import timedelta, datetime
from flask import request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from flasgger import swag_from
from mistune.plugins.ruby import parse_ruby

from services import app, db, logger
from services.models.models import Role, Rc, Fc, Insurance, Puc
from services.payload.user import swagger_loc
from utils.auth import authorize


# Create a PUC record
url=app.config['API_URL']
@app.route(url+"/puc/create_puc", methods=["POST"])
@swag_from(swagger_loc + "/puc/create_puc.yml")
@authorize(["subuser", "admin"])
def create_puc(user_id,*args):

    data = request.json
    new_puc = Puc(
        puc_id=data['puc_id'],
        registration_date=data.get('registration_date'),
        expire_date=data.get('expire_date'),
        vehicle_id=data.get('vehicle_id'),
        created_by=data.get('created_by'),
        modified_by=data.get('modified_by'),
        file_path=data.get('file_path')
    )
    db.session.add(new_puc)
    db.session.commit()
    logger.info(f"Puc created: id={new_puc.id}, by user_id={user_id}")

    return jsonify({"message": "PUC created successfully", "id": new_puc.id}), 201



# Get all PUC records
@app.route(url+"/puc/getall_puc", methods=["GET"])
@swag_from(swagger_loc + "/puc/getall_puc.yml")
@authorize(["subuser", "admin"])
def get_all_pucs():
    puc_list = Puc.query.all()
    return jsonify([{
        "id": puc.id,
        "puc_id": puc.puc_id,
        "registration_date": puc.registration_date,
        "expire_date": puc.expire_date,
        "vehicle_id": puc.vehicle_id,
        "created_on": puc.created_on,
        "created_by": puc.created_by,
        "modified_on": puc.modified_on,
        "modified_by": puc.modified_by,
        "file_path": puc.file_path
    } for puc in puc_list]), 200


# Get PUC by ID
@app.route(url+"/puc/getby_pucid/<int:id>", methods=["GET"])
@swag_from(swagger_loc + "/puc/getby_pucid.yml")
@authorize(["subuser", "admin"])
def get_puc_by_id(id):
    puc = Puc.query.get(id)

    if not puc:
        return jsonify({"message": "PUC not found"}), 404

    return jsonify({
        "id": puc.id,
        "puc_id": puc.puc_id,
        "registration_date": puc.registration_date,
        "expire_date": puc.expire_date,
        "vehicle_id": puc.vehicle_id,
        "created_on": puc.created_on,
        "created_by": puc.created_by,
        "modified_on": puc.modified_on,
        "modified_by": puc.modified_by,
        "file_path": puc.file_path
    }), 200


# Update an existing PUC record
@app.route(url+"/puc/update_puc/<int:id>", methods=["PUT"])
@swag_from(swagger_loc + "/puc/update_puc.yml")
@authorize(["subuser", "admin"])
def update_puc(id,user_id,*args):

    data = request.json
    puc = Puc.query.get(id)

    if not puc:
        return jsonify({"message": "PUC not found"}), 404

    puc.puc_id = data.get('puc_id', puc.puc_id)
    puc.registration_date = data.get('registration_date', puc.registration_date)
    puc.expire_date = data.get('expire_date', puc.expire_date)
    puc.vehicle_id = data.get('vehicle_id', puc.vehicle_id)
    puc.modified_by = data.get('modified_by', puc.modified_by)
    puc.file_path = data.get('file_path', puc.file_path)

    db.session.commit()
    logger.info(f"Puc Updated: id={puc.id}, by user_id={user_id}")

    return jsonify({"message": "PUC updated successfully","id":id }), 200


# Delete a PUC record
@app.route(url+"/puc/del_puc/<int:id>", methods=["DELETE"])
@swag_from(swagger_loc + "/puc/del_puc.yml")
@authorize(["subuser", "admin"])
def delete_puc(id,user_id,*args):

    puc = Puc.query.get(id)

    if not puc:
        return jsonify({"message": "PUC not found"}), 404

    db.session.delete(puc)
    db.session.commit()
    logger.info(f"Puc Deleted: id={puc.id}, by user_id={user_id}")

    return jsonify({"message": "PUC deleted successfully" , "id":id}), 200