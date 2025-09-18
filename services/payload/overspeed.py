from flasgger import swag_from
from sqlalchemy import func
from services import app, db
from flask import  jsonify
from services.models.models import User, Vehicle,TrackingData,\
    MapVehicleType
from utils.auth import authorize
from sqlalchemy import cast, Integer
from datetime import date

today = date.today()
from services.payload.user import swagger_loc


@app.route("/dashboard/overspeed", methods=['GET'])
@swag_from(swagger_loc + "/dashboard/overspeed.yml")
@authorize(["subuser", "admin", "superadmin"])
def overspeed(user_id,*args):
    try:
        user=User.query.filter_by(user_id=user_id).first()
        vehicles=Vehicle.query.filter_by(company_id=user.company_id).all()
        total_overspeed_count=0
        overspeed_vehicles_data=[]
        for i in vehicles:
            vehiclespeed=MapVehicleType.query.filter_by(vehicle_type_id=i.vehicle_type_id).first()
            SPEED_LIMIT =vehiclespeed.speed_limit
            overspeed_count = (
                db.session.query(func.count(TrackingData.id))
                .filter(
                    TrackingData.vehicle_reg_no == i.vehicle_number,  # Filter per vehicle
                    cast(TrackingData.speed, Integer) > SPEED_LIMIT  # Overspeed condition

                )
                .scalar()
            )

            if overspeed_count >0:

                total_overspeed_count=total_overspeed_count+overspeed_count
                vehicle_data = (
                    TrackingData.query
                    .filter(
                        TrackingData.vehicle_reg_no == i.vehicle_number,  # Specific vehicle
                        TrackingData.speed > SPEED_LIMIT  # Speed condition
                    )
                    .all()
                )

                for data in vehicle_data:
                    result={

                        "vehicle_number":data.vehicle_reg_no,
                        "location":[data.latitude,data.longitude],
                        "date":data.date.strftime("%Y-%m-%d"),
                        "time":data.time.strftime("%H:%M:%S"),
                        "speed":data.speed
                    }
                    overspeed_vehicles_data.append(result)




        return jsonify({"total_count":total_overspeed_count, "overspeed_data": overspeed_vehicles_data}), 200


    except Exception as e:
        print(e)

        return jsonify({"message": "Something went wrong", "type": "failure", "error": str(e)}), 400