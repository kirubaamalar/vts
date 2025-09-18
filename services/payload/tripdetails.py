from flask import request, jsonify
from services.models.models import TripDetails
from services import db, app
from utils.auth import authorize
from flasgger import swag_from
from services import logger
from datetime import datetime
swagger_loc=app.config['SWAGGER_LOC']
url=app.config['API_URL']

@app.route("/trip/create", methods=['POST'])
@swag_from(swagger_loc+"/trip_details/trip_details_save.yml")
@authorize(["subuser", "admin", "customeradmin"])
def create_trip(user_id):
    try:
        data = request.get_json()

        manufacturer_depo = data['manufacturer_depo']
        eso_name = data['eso_name']
        eso_number = int(data['eso_number'])
        start_location = data['start_location']
        end_location = data['end_location']
        total_distance = float(data.get('total_distance', 0.0))
        driver_number = data['driver_number']
        status = data['status']
        vehicle_id = data['vehicle_id']
        route_id = data['route_id']
        driver_id = data['driver_id']

        # Handle `end_date`
        end_date = data.get('end_date')
        if end_date:
            try:
                # Try parsing as `YYYY-MM-DDTHH:MM:SSZ`
                end_date = datetime.strptime(end_date, "%Y-%m-%dT%H:%M:%SZ").date()
            except ValueError:
                try:
                    # Try parsing as `YYYY-MM-DD`
                    end_date = datetime.strptime(end_date, "%Y-%m-%d").date()
                except ValueError:
                    return jsonify({"type": "failure", "message": "Invalid end_date format"}), 400
        else:
            end_date = None  # If not provided, store as NULL

        # Create trip instance
        new_trip = TripDetails(
            manufacturer_depo=manufacturer_depo,
            eso_name=eso_name,
            eso_number=eso_number,
            start_location=start_location,
            end_date=end_date,  # Will be NULL if not provided
            end_location=end_location,
            total_distance=total_distance,
            driver_number=driver_number,
            status=status,
            vehicle_id=vehicle_id,
            route_id=route_id,
            driver_id=driver_id
        )

        db.session.add(new_trip)
        db.session.commit()
        logger.info(f"Trip created: id:{new_trip.trip_id} accessed_by:{user_id}")

        return jsonify({
            "type": "success",
            "message": "Trip created successfully",
            "trip_id": new_trip.trip_id,
            "start_date": new_trip.start_date.strftime('%Y-%m-%d %H:%M:%S')
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({"message": "Something went wrong", "type": "failure", "error": str(e)}), 400

@app.route("/trip/all", methods=['GET'])
@swag_from(swagger_loc+"/trip_details/trip_details_getall.yml")
@authorize(["subuser", "admin","customeradmin"])
def get_all_trips():
    try:
        trips = TripDetails.query.all()
        trip_list = [{
            "trip_id": trip.trip_id,
            "manufacturer_depo": trip.manufacturer_depo,
            "eso_name": trip.eso_name,
            "eso_number": trip.eso_number,
            "start_location": trip.start_location,
            "start_date": trip.start_date.strftime('%Y-%m-%d %H:%M:%S'),
            "end_date": trip.end_date.strftime('%Y-%m-%d %H:%M:%S') if trip.end_date else None,
            "end_location": trip.end_location,
            "total_distance": trip.total_distance,
            "driver_number": trip.driver_number,
            "status": trip.status,
            "vehicle_id": trip.vehicle_id,
            "route_id": trip.route_id,
            "driver_id": trip.driver_id
        } for trip in trips]

        return jsonify({"type": "success", "trips": trip_list}), 200

    except Exception as e:
        print(e)
        return jsonify({"message": "Something went wrong", "type": "failure", "error": str(e)}), 400


@app.route("/trip/<int:trip_id>", methods=['GET'])
@swag_from(swagger_loc+"/trip_details/trip_details_getbyid.yml")
@authorize(["subuser", "admin","customeradmin"])
def get_trip_by_id(trip_id):
    try:
        trip = TripDetails.query.get(trip_id)
        if not trip:
            return jsonify({"type": "failure", "message": "Trip not found"}), 404

        trip_data = {
            "trip_id": trip.trip_id,
            "manufacturer_depo": trip.manufacturer_depo,
            "eso_name": trip.eso_name,
            "eso_number": trip.eso_number,
            "start_location": trip.start_location,
            "start_date": trip.start_date.strftime('%Y-%m-%d %H:%M:%S'),
            "end_date": trip.end_date.strftime('%Y-%m-%d %H:%M:%S') if trip.end_date else None,
            "end_location": trip.end_location,
            "total_distance": trip.total_distance,
            "driver_number": trip.driver_number,
            "status": trip.status,
            "vehicle_id": trip.vehicle_id,
            "route_id": trip.route_id,
            "driver_id": trip.driver_id
        }

        return jsonify({"type": "success", "trip": trip_data}), 200

    except Exception as e:
        print(e)
        return jsonify({"message": "Something went wrong", "type": "failure", "error": str(e)}), 400

@app.route("/trip/update/<int:trip_id>", methods=['PUT'])
@swag_from(swagger_loc+"/trip_details/trip_details_update.yml")
@authorize(["subuser", "admin","customeradmin"])
def update_trip(trip_id, user_id):
    try:
        trip = TripDetails.query.get(trip_id)
        if not trip:
            return jsonify({"type": "failure", "message": "Trip not found"}), 404

        data = request.get_json()

        trip.manufacturer_depo = data.get('manufacturer_depo', trip.manufacturer_depo)
        trip.eso_name = data.get('eso_name', trip.eso_name)
        trip.eso_number = data.get('eso_number', trip.eso_number)
        trip.start_location = data.get('start_location', trip.start_location)
        trip.end_location = data.get('end_location', trip.end_location)
        trip.total_distance = data.get('total_distance', trip.total_distance)
        trip.driver_number = data.get('driver_number', trip.driver_number)
        trip.status = data.get('status', trip.status)
        trip.vehicle_id = data.get('vehicle_id', trip.vehicle_id)
        trip.route_id = data.get('route_id', trip.route_id)
        trip.driver_id = data.get('driver_id', trip.driver_id)

        # Convert end_date to proper format if present
        end_date = data.get('end_date')
        if end_date:
            try:
                # Handle 'YYYY-MM-DDTHH:MM:SSZ' format
                end_date = datetime.strptime(end_date, "%Y-%m-%dT%H:%M:%SZ").date()
            except ValueError:
                try:
                    # Handle 'YYYY-MM-DD' format
                    end_date = datetime.strptime(end_date, "%Y-%m-%d").date()
                except ValueError:
                    return jsonify({"type": "failure", "message": "Invalid end_date format"}), 400
            trip.end_date = end_date

        db.session.commit()
        logger.info(f"Trip updated: id:{trip.trip_id} accessed_by:{user_id}")

        return jsonify({"type": "success", "message": "Trip updated successfully"}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({"message": "Something went wrong", "type": "failure", "error": str(e)}), 400
@app.route("/trip/delete/<int:trip_id>", methods=['DELETE'])
@swag_from(swagger_loc+"/trip_details/trip_details_delete.yml")
@authorize(["subuser", "admin","customeradmin"])
def delete_trip(trip_id,user_id):
    try:
        trip = TripDetails.query.get(trip_id)
        if not trip:
            return jsonify({"type": "failure", "message": "Trip not found"}), 404

        db.session.delete(trip)
        db.session.commit()
        logger.info(f"Company Deleted  ID:{trip.trip_id} accessed_by:{user_id}  ")

        return jsonify({"type": "success", "message": "Trip deleted successfully"}), 200

    except Exception as e:
        print(e)
        db.session.rollback()
        return jsonify({"message": "Something went wrong", "type": "failure", "error": str(e)}), 400
