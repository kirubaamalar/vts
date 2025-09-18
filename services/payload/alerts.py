from flask import request, jsonify
from flasgger import swag_from
from services import app, db, logger
from services.models.models import Alerts,Vehicle
from services.payload.user import swagger_loc
from utils.auth import authorize
from datetime import datetime
from pytz import timezone


url = app.config['API_URL']

# Create Alert
@app.route(url + "/alerts/create_alert", methods=["POST"])
@swag_from(swagger_loc +"/alerts/create_alert.yml")
@authorize(["admin", "user"])
def create_alert(user_id, *args):
    try:
        data = request.get_json()
        vehicle_number = data.get("vehicle_number")
        alert_type = data.get("alert_type")
        message = data.get("message")  # Get message from request

        if not vehicle_number or not alert_type:
            return jsonify({"message": "Vehicle number and alert type are required"}), 400

        vehicle = Vehicle.query.filter_by(vehicle_number=vehicle_number).first()
        if not vehicle:
            return jsonify({"message": "Vehicle not found"}), 404

        # Create alert with message
        new_alert = Alerts(
            vehicle_id=vehicle.vehicle_id,
            alert_type=alert_type,
            message=message,  # Ensure message is saved
            datetime=datetime.now(timezone("Asia/Kolkata"))  # Ensure timestamp is saved
        )

        db.session.add(new_alert)
        db.session.commit()
        logger.info(f"Alert created: id={new_alert.alert_id}, by user_id={user_id}")

        return jsonify({"message": "Alert created successfully", "alert_id": new_alert.alert_id}), 201

    except Exception as e:
        logger.error(f"Error creating alert: {str(e)}")
        db.session.rollback()
        return jsonify({"message": f"Something went wrong: {str(e)}"}), 500


# Get All Alerts
@app.route(url + "/alerts/get_alerts", methods=["GET"])
@swag_from(swagger_loc +"/alerts/get_alerts.yml")
@authorize(["admin", "user"])
def get_alerts(user_id, *args):
    try:
        alerts = Alerts.query.all()
        alerts_list = [{
            "alert_id": alert.alert_id,
            "vehicle_id": alert.vehicle_id,
            "alert_type": alert.alert_type
        } for alert in alerts]
        return jsonify(alerts_list), 200

    except Exception as e:
        logger.error(f"Error getting alerts: {e}")
        return jsonify({"message": "Something went wrong"}), 400


# Get Alert by ID
@app.route(url + "/alerts/get_alert/<int:alert_id>", methods=["GET"])
@swag_from(swagger_loc +"/alerts/get_alert_byid.yml")
@authorize(["admin", "user"])
def get_alert(alert_id, user_id, *args):
    try:
        alert = Alerts.query.get_or_404(alert_id)
        return jsonify({
            "alert_id": alert.alert_id,
            "vehicle_id": alert.vehicle_id,
            "alert_type": alert.alert_type
        }), 200
    except Exception as e:
        logger.error(f"Error fetching alert: {e}")
        return jsonify({"message": "Alert not found"}), 404


# Update Alert
@app.route(url + "/alerts/update_alert/<int:alert_id>", methods=["PUT"])
@swag_from(swagger_loc +"/alerts/update_alert.yml")
@authorize(["admin", "user"])
def update_alert(alert_id, user_id, *args):
    try:
        data = request.get_json()
        alert = Alerts.query.get_or_404(alert_id)

        # Update fields
        alert.alert_type = data.get("alert_type", alert.alert_type)
        alert.message = data.get("message", alert.message)  # Ensure message is updated
        alert.datetime = datetime.now(timezone("Asia/Kolkata"))  # Update timestamp

        db.session.commit()
        logger.info(f"Alert updated: id={alert.alert_id}, by user_id={user_id}")

        return jsonify({"message": "Alert updated successfully"}), 200

    except Exception as e:
        logger.error(f"Error updating alert: {str(e)}")
        db.session.rollback()
        return jsonify({"message": f"Something went wrong: {str(e)}"}), 500


# Delete Alert
@app.route(url + "/alerts/del_alert/<int:alert_id>", methods=["DELETE"])
@swag_from(swagger_loc +"/alerts/del_alert.yml")
@authorize(["admin"])
def delete_alert(alert_id, user_id, *args):
    try:
        alert = Alerts.query.get_or_404(alert_id)
        db.session.delete(alert)
        db.session.commit()
        logger.info(f"Alert deleted: id={alert_id}, by user_id={user_id}")
        return jsonify({"message": "Alert deleted successfully"}), 200
    except Exception as e:
        logger.error(f"Error deleting alert: {e}")
        db.session.rollback()
        return jsonify({"message": "Something went wrong"}), 500
