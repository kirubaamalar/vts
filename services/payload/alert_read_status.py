from flasgger import swag_from
from services import app,db
from flask import request,jsonify
from services.models.models import AlertReadStatus
from services import logger
from services.payload.user import swagger_loc
from utils.auth import authorize

url = app.config['API_URL']
#post method
@app.route(url + "/alert/read-status/create", methods=['POST'])
@swag_from(swagger_loc + "/alert_read_status/create_alert_read_status.yml")
@authorize(["subuser", "admin"])
def create_alert_read_status(user_id):
    try:
        data = request.get_json()
        alert_id = data['alert_id']
        read_status = data.get('read_status', False)  # Default to False if not provided

        if AlertReadStatus.query.filter_by(alert_id=alert_id).first():
            return jsonify({"type": "failure", "message": "Alert read status already exists for this alert"}), 409

        new_alert_read_status = AlertReadStatus(
            alert_id=alert_id,
            read_status=read_status
        )

        db.session.add(new_alert_read_status)
        db.session.commit()
        logger.info(f"Alert Read Status Created  ID:{new_alert_read_status.id} accessed_by:{user_id}  ")
        return jsonify({"type": "success", "message": "Alert read status created successfully", "id": new_alert_read_status.id}), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({"message": "Something Went Wrong!!!", "type": "failure"}), 400

#get all method
@app.route(url + "/alert/read-status/all", methods=['GET'])
@swag_from(swagger_loc + "/alert_read_status/getall_alert_read_status.yml")
@authorize(["subuser", "admin"])
def get_all_alert_read_status(user_id):
    try:
        alert_read_statuses = AlertReadStatus.query.all()
        alert_read_status_list = []

        for alert in alert_read_statuses:
            alert_data = {
                'id': alert.id,
                'alert_id': alert.alert_id,
                'read_status': alert.read_status
            }
            alert_read_status_list.append(alert_data)

        return jsonify({"type": "success", "alert_read_statuses": alert_read_status_list}), 200

    except Exception as e:
        return jsonify({"message": "Something Went Wrong!!!", "type": "failure"}), 400

#get by id method
@app.route(url + "/alert/read-status/getById/<int:id>", methods=['GET'])
@swag_from(swagger_loc + "/alert_read_status/get_alert_read_status_by_id.yml")
@authorize(["subuser", "admin"])
def get_alert_read_status_by_id(user_id, id):
    try:
        alert_read_status = AlertReadStatus.query.get(id)

        if not alert_read_status:
            return jsonify({"message": "Alert Read Status not found", "type": "failure"}), 404

        alert_data = {
            'id': alert_read_status.id,
            'alert_id': alert_read_status.alert_id,
            'read_status': alert_read_status.read_status
        }

        return jsonify({"type": "success", "alert_read_status": alert_data}), 200

    except Exception as e:
        return jsonify({"message": "Something Went Wrong!!!", "type": "failure"}), 500


#update method...
@app.route(url + "/alert/read-status/update/<int:id>", methods=['PUT'])
@swag_from(swagger_loc + "/alert_read_status/update_alert_read_status.yml")
@authorize(["subuser", "admin"])
def update_alert_read_status(user_id, id):
    try:
        data = request.get_json()
        alert_read_status = AlertReadStatus.query.get(id)

        if not alert_read_status:
            return jsonify({"type": "failure", "message": "Alert Read Status not found"}), 404

        alert_read_status.alert_id = data.get('alert_id', alert_read_status.alert_id)
        alert_read_status.read_status = data.get('read_status', alert_read_status.read_status)

        db.session.commit()
        logger.info(f"Alert Read Status Updated  ID:{alert_read_status.id} accessed_by:{user_id}  ")
        return jsonify({"type": "success", "message": "Alert Read Status updated successfully", "id": alert_read_status.id}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({"message": "Something Went Wrong!!!", "type": "failure"}), 400


#Delete method
@app.route(url + "/alert/read-status/delete/<int:id>", methods=['DELETE'])
@swag_from(swagger_loc + "/alert_read_status/delete_alert_read_status.yml")
@authorize(["subuser", "admin"])
def delete_alert_read_status(id, user_id):
    try:
        alert_read_status = AlertReadStatus.query.get(id)

        if not alert_read_status:
            return jsonify({"type": "failure", "message": "Alert Read Status not found"}), 404

        db.session.delete(alert_read_status)
        db.session.commit()
        logger.info(f"Alert Read Status Deleted  ID:{alert_read_status.id} accessed_by:{user_id}  ")
        return jsonify({"type": "success", "message": "Alert Read Status deleted successfully"}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({"message": "Something Went Wrong!!!", "type": "failure"}), 400
