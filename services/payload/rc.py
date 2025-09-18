from datetime import timedelta, datetime
from flask import request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from flasgger import swag_from
from services import app, db, logger
from services.models.models import Role, Rc
from services.payload.user import swagger_loc
from utils.auth import authorize

url=app.config['API_URL']
@app.route(url+"/rc/create_rc", methods=["POST"])
@swag_from(swagger_loc + "/rc/create_rc.yml")
@authorize(["subuser", "admin"])


#@swag_from(swagger_loc + "/")
def create_rc(user_id,*args):

    data = request.json
    new_rc = Rc(
        rc_id=data['rc_id'],
        registration_date=data.get('registration_date'),
        expire_date=data.get('expire_date'),
        vehicle_id=data.get('vehicle_id'),
        created_by=data.get('created_by'),
        modified_by=data.get('modified_by'),
        file_path=data.get('file_path')
    )
    db.session.add(new_rc)
    db.session.commit()
    logger.info(f"Rc created: id={new_rc.id}, by user_id={user_id}")

    return jsonify({"message": "RC created successfully", "id": new_rc.id}), 201

# Get all RC records
@app.route(url+"/rc/getall_rc", methods=["GET"])
@swag_from(swagger_loc + "/rc/getall_rc.yml")
@authorize(["subuser", "admin"])


def get_all_rc():
    rc_list = Rc.query.all()
    return jsonify([{
        "id": rc.id,
        "rc_id": rc.rc_id,
        "registration_date": rc.registration_date,
        "expire_date": rc.expire_date,
        "vehicle_id": rc.vehicle_id,
        "created_on": rc.created_on,
        "created_by": rc.created_by,
        "modified_on": rc.modified_on,
        "modified_by": rc.modified_by,
        "file_path": rc.file_path
    } for rc in rc_list]), 200

# Get RC by ID
@app.route(url+"/rc/getrc_byid/<int:rc_id>", methods=["GET"])
@swag_from(swagger_loc + "/rc/getby_rcid.yml")
@authorize(["subuser", "admin"])
def get_rc_by_id(rc_id):
    rc = Rc.query.get(rc_id)
    if not rc:
        return jsonify({"message": "RC not found"}), 404
    return jsonify({
        "id": rc.id,
        "rc_id": rc.rc_id,
        "registration_date": rc.registration_date,
        "expire_date": rc.expire_date,
        "vehicle_id": rc.vehicle_id,
        "created_on": rc.created_on,
        "created_by": rc.created_by,
        "modified_on": rc.modified_on,
        "modified_by": rc.modified_by,
        "file_path": rc.file_path
    }), 200


# Update RC
@app.route(url+"/rc/update_rc/<int:rc_id>", methods=["PUT"])
@swag_from(swagger_loc + "/rc/update_rc.yml")
@authorize(["subuser", "admin"])


def update_rc(rc_id,user_id,*args):

    data = request.json
    rc = Rc.query.get(rc_id)
    if not rc:
        return jsonify({"message": "RC not found"}), 404

    rc.rc_id = data.get('rc_id', rc.rc_id)
    rc.registration_date = data.get('registration_date', rc.registration_date)
    rc.expire_date = data.get('expire_date', rc.expire_date)
    rc.vehicle_id = data.get('vehicle_id', rc.vehicle_id)
    rc.modified_by = data.get('modified_by', rc.modified_by)
    rc.file_path = data.get('file_path', rc.file_path)
    rc.modified_on = datetime.utcnow()

    db.session.commit()
    logger.info(f"Rc Updated: id={rc.id}, by user_id={user_id}")

    return jsonify({"message": "RC updated successfully","rc_id":rc_id}), 200



# Delete RC

@app.route(url+"/rc/del_rc/<int:rc_id>", methods=["DELETE"])
@swag_from(swagger_loc + "/rc/del_rc.yml")
@authorize(["subuser", "admin"])
def delete_rc(rc_id,user_id,*args):

    rc = Rc.query.get(rc_id)
    if not rc:
        return jsonify({"message": "RC not found"}), 404

    db.session.delete(rc)
    db.session.commit()
    logger.info(f"Rc Deleted: id={rc.id}, by user_id={user_id}")

    return jsonify({"message": f"RC_id:{rc_id} deleted successfully"}), 200