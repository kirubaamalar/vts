from flasgger import swag_from
from flask_jwt_extended import jwt_required, get_jwt_identity
from sqlalchemy import and_, func
from datetime import datetime, timedelta
from services import app, db
from flask import request, jsonify
from services.models.models import User, Role, Permission, Role_Permission, Company, Vehicle, TrackingData
from services import logger
from utils.auth import authorize
from geopy.distance import geodesic
from datetime import date

today = date.today()
from services.payload.user import swagger_loc


@app.route("/dashboard/vehicle_stat", methods=['GET'])
@swag_from(swagger_loc + "/dashboard/vehicle_stat.yml")
@authorize(["subuser", "admin", "superadmin"])
def vehicle_stat(user_id, *args):
    try:
        global run, idle, stop, nodata
        run = 0
        idle = 0
        stop = 0
        nodata = 0
        run_data = []
        nodata_data = []
        idle_data = []
        stop_data = []
        user = User.query.filter_by(user_id=user_id).first()
        vehicle = Vehicle.query.filter_by(company_id=user.company_id).all()

        for i in vehicle:

            travel_time_hours = (
                db.session.query(
                    (func.extract("epoch", func.max(TrackingData.time) - func.min(TrackingData.time)) / 3600).label(
                        "travel_time_hours")
                )
                .filter(
                    TrackingData.date.between(today, today),
                    TrackingData.vehicle_reg_no == i.vehicle_number
                )
                .scalar()
            )
            if travel_time_hours:
                today_traveled = f"{travel_time_hours} km"
            else:
                today_traveled = "0.0 km"
            tracking_data = TrackingData.query.filter_by(vehicle_reg_no=i.vehicle_number) \
                .order_by(TrackingData.created_on.desc()) \
                .first()
            if tracking_data:
                if tracking_data.ignition_status == '0':
                    data = {
                        "vehicle_number": tracking_data.vehicle_reg_no,
                        "location": [tracking_data.latitude, tracking_data.longitude],
                        "ignition_status": "off",
                        "speed": tracking_data.speed,
                        "today_traveled": today_traveled
                    }
                    stop_data.append(data)
                    stop = stop + 1
                elif tracking_data.ignition_status == '1':
                    fifteen_minutes_ago = datetime.utcnow() - timedelta(minutes=15)
                    one_minute_ago = datetime.utcnow() - timedelta(minutes=1)
                    one_minute_ahead = datetime.utcnow() + timedelta(minutes=1)

                    # Fetch geofence center (last 15 minutes)
                    geofence_center = (
                        db.session.query(TrackingData.latitude, TrackingData.longitude)
                        .filter(
                            TrackingData.created_on >= fifteen_minutes_ago,
                            TrackingData.vehicle_number == "your_vehicle_number"
                        )
                        .all()
                    )

                    print(geofence_center)

                    # Fetch current location (last 1 minute)
                    current_loc = (
                        db.session.query(TrackingData.latitude, TrackingData.longitude)
                        .filter(
                            and_(
                                TrackingData.created_on >= one_minute_ago,
                                TrackingData.created_on <= one_minute_ahead,
                                TrackingData.vehicle_number == "your_vehicle_number"
                            )
                        )
                        .all()
                    )
                    print(current_loc)
                    vehicle_location = (current_loc[0], current_loc[1])

                    distance = geodesic(geofence_center, vehicle_location).meters  # Calculate distance in meters
                    print(distance)
                    data = {
                        "vehicle_number": tracking_data.vehicle_reg_no,
                        "location": [tracking_data.latitude, tracking_data.longitude],
                        "ignition_status": "on",
                        "speed": tracking_data.speed,
                        "today_traveled": today_traveled
                    }
                    if distance > 30:

                        run_data.append(data)
                        run =run + 1
                    else:

                        idle_data.append(data)
                        idle = idle + 1
            else:
                data = {
                    "vehicle_number": i.vehicle_number,
                    "location": "unknown",
                    "ignition_status": "unknown",
                    "speed": "unknown",
                    "today_traveled": "unknown"
                }
                nodata_data.append(data)
                nodata = nodata + 1

        return jsonify({"run_data": run_data, "nodata": nodata_data, "stop_data": stop_data, "idle_data": idle_data,
                        "run_count": run, "stop_count": stop, "idle_count": idle, "nodata_count": nodata}), 200
    except Exception as e:
        print(e)
        return jsonify({"message": "Something went wrong", "type": "failure"}), 500
