


from datetime import timedelta, datetime
from flask import request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from flasgger import swag_from
from mistune.plugins.ruby import parse_ruby

from services import app, db, logger
from services.models.models import Role, Rc, Fc
from services.payload.user import swagger_loc
from utils.auth import authorize



# Create FC record
url=app.config['API_URL']
@app.route(url+"/fc/create_fc", methods=["POST"])
@swag_from(swagger_loc + "/fc/create_fc.yml")
@authorize(["subuser", "admin"])
def create_fc(user_id,*args):

    data = request.json
    new_fc = Fc(
        fc_id=data['fc_id'],
        registration_date=data.get('registration_date'),
        expire_date=data.get('expire_date'),
        vehicle_id=data.get('vehicle_id'),
        created_by=data.get('created_by'),
        modified_by=data.get('modified_by'),
        file_path=data.get('file_path')
    )
    db.session.add(new_fc)
    db.session.commit()

    logger.info(f"fc created: id={new_fc.id}, by user_id={user_id}")

    return jsonify({"message": "FC created successfully", "id": new_fc.id}), 201

# Get all FC records
@app.route(url+"/fc/getall_fc", methods=["GET"])
@swag_from(swagger_loc + "/fc/getall_fc.yml")
@authorize(["subuser", "admin"])
def get_all_fc():

    fc_list = Fc.query.all()
    return jsonify([{
        "id": fc.id,
        "fc_id": fc.fc_id,
        "registration_date": fc.registration_date,
        "expire_date": fc.expire_date,
        "vehicle_id": fc.vehicle_id,
        "created_on": fc.created_on,
        "created_by": fc.created_by,
        "modified_on": fc.modified_on,
        "modified_by": fc.modified_by,
        "file_path": fc.file_path
    } for fc in fc_list]), 200


# Get FC record by ID
@app.route(url+"/fc/<int:id>", methods=["GET"])
@swag_from(swagger_loc + "/fc/getby_fcid.yml")
@authorize(["subuser", "admin"])
def get_fc_by_id(id):
    fc = Fc.query.get(id)
    if not fc:
        return jsonify({"message": "FC not found"}), 404
    return jsonify([{
        "id": fc.id,
        "fc_id": fc.fc_id,
        "registration_date": fc.registration_date,
        "expire_date": fc.expire_date,
        "vehicle_id": fc.vehicle_id,
        "created_on": fc.created_on,
        "created_by": fc.created_by,
        "modified_on": fc.modified_on,
        "modified_by": fc.modified_by,
        "file_path": fc.file_path
    } ]), 200


# Update FC record by ID
@app.route(url+"/fc/update_fc/<int:id>", methods=["PUT"])
@swag_from(swagger_loc + "/fc/create_fc.yml")
@authorize(["subuser", "admin"])
def update_fc(id,user_id,*args):

    data = request.json
    fc = Fc.query.get(id)
    if not fc:
        return jsonify({"message": "FC not found"}), 404

    fc.fc_id = data.get('fc_id', fc.fc_id)
    fc.registration_date = data.get('registration_date', fc.registration_date)
    fc.expire_date = data.get('expire_date', fc.expire_date)
    fc.vehicle_id = data.get('vehicle_id', fc.vehicle_id)
    fc.modified_by = data.get('modified_by', fc.modified_by)
    fc.file_path = data.get('file_path', fc.file_path)

    db.session.commit()
    logger.info(f"fc updated: id={fc.id}, by user_id={user_id}")

    return jsonify({"message": "FC updated successfully","id":id}), 200

# Delete FC record by ID
@app.route(url+"/fc/<int:id>", methods=["DELETE"])
@swag_from(swagger_loc + "/fc/del_fc.yml")
@authorize(["subuser", "admin"])
def delete_fc(id,user_id,*args):

    fc = Fc.query.get(id)
    if not fc:
        return jsonify({"message": "FC not found"}), 404
    db.session.delete(fc)
    db.session.commit()
    logger.info(f"fc deleted: id={fc.id}, by user_id={user_id}")

    return jsonify({"message": "FC deleted successfully"}), 200