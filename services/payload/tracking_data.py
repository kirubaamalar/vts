from services import app,db
from flask import request,jsonify
from services.models.models import User, Role, Permission, Role_Permission, Company, Vehicle, TrackingData
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from flasgger import swag_from
from datetime import datetime ,timedelta
from services import logger


swagger_loc=app.config['SWAGGER_LOC']
app.config['JWT_SECRET_KEY'] = 'tasmac'
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(minutes=30)
jwt = JWTManager(app)

def get_last_vehicle_data(vehicle_number):
    last_data = TrackingData.query.filter_by(vehicle_reg_no=vehicle_number)\
        .order_by(TrackingData.created_on.desc())\
        .first()

    if last_data:
        response = {
             "vehicle_number":last_data.vehicle_reg_no,
            "imei":last_data.imei,
            "date": last_data.date.strftime("%Y-%m-%d"),
            "time":last_data.time.strftime("%H:%M:%S"),
            "latitude":last_data.latitude,
            "latitude_dir":last_data.latitude_dir,
            "longitude":last_data.longitude,
            "longitude_dir":last_data.longitude_dir,
            "speed": last_data.speed,
            "heading":last_data.heading,
            "isGPSFixed": last_data.gps_fix,
            "ignitionStatus": last_data.ignition_status,
            "internalBatteryVoltage": last_data.internal_battery_voltage,
            "mainPowerStatus": last_data.main_power_status,
            "emergencyStatus": last_data.emergency_status,

                }

        print(response)
        return response


@app.route("/GetTrackingData",methods=['GET'])
@swag_from(swagger_loc+"/trackingdata/lastdata.yml")
@jwt_required()
def GetTrackingData(*args):
    current_user = get_jwt_identity()

    try:
        user = User.query.filter_by(username=current_user).first()
        vehicles=Vehicle.query.filter_by(company_id=user.company_id).all()
        vehicle_ids = [vehicle.vehicle_number for vehicle in vehicles]
        result=[]
        for vehicle in vehicle_ids:
            out=get_last_vehicle_data(vehicle)
            result.append(out)

        return result


    except Exception as e:
        return jsonify({"message": "Something Went Wrong!!!", "type": "failure"}), 400


@app.route("/GetPlaybackData",methods=['POST'])
@swag_from(swagger_loc+"/trackingdata/playbackdata.yml")
@jwt_required()
def GetPlaybackData(*args):

    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "Missing JSON data"}), 400

        vehicle_number = data.get("vehicle_number")
        start_date = data.get("start_date")
        end_date = data.get("end_date")

        if not all([vehicle_number, start_date, end_date]):
            return jsonify({"error": "Missing required fields"}), 400
        tracking_data = (
            TrackingData.query
            .filter(TrackingData.vehicle_reg_no == vehicle_number)
            .filter(TrackingData.date.between(start_date, end_date))
            .order_by(TrackingData.date.asc())
            .all()  # Fetch all matching records
        )
        result=[]
        for last_data in tracking_data:
            response = {
                "vehicle_number": last_data.vehicle_reg_no,
                "imei": last_data.imei,
                "date": last_data.date.strftime("%Y-%m-%d"),
                "time": last_data.time.strftime("%H:%M:%S"),
                "latitude": last_data.latitude,
                "latitude_dir": last_data.latitude_dir,
                "longitude": last_data.longitude,
                "longitude_dir": last_data.longitude_dir,
                "speed": last_data.speed,
                "heading": last_data.heading,
                "isGPSFixed": last_data.gps_fix,
                "ignitionStatus": last_data.ignition_status,
                "internalBatteryVoltage": last_data.internal_battery_voltage,
                "mainPowerStatus": last_data.main_power_status,
                "emergencyStatus": last_data.emergency_status,

            }
            result.append(response)


        return result


    except Exception as e:
        print(e)
        return jsonify({"message": "Something Went Wrong!!!", "type": "failure"}), 400