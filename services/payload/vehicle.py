from flask import request, jsonify
from flask_jwt_extended import jwt_required ,get_jwt_identity

from services.models.models import Vehicle, Device, Permit, User
from flasgger import swag_from
from services import db, app ,logger
from utils.auth import authorize
# for bulimport
from werkzeug.utils import secure_filename
import os
import pandas as pd

swagger_loc=app.config['SWAGGER_LOC']
url=app.config['API_URL']
@app.route(url+"/vehicle/create", methods=['POST'])
@swag_from(swagger_loc+"/vehicle/vehicle_create.yml")
@authorize(["subuser", "admin","customeradmin"])
def create_vehicle(user_id):
    try:
        data = request.get_json()
        vehicle_number = data['vehicle_number']
        engine_number = data.get('engine_number')
        chassis_number = data.get('chassis_number')
        vehicle_status=data.get('vehicle_status')
        company_id = data['company_id']
        device_id = data['device_id']
        permit_names = data.get('permit_name', [])  # List of permit names
        # Check if vehicle already exists
        if Vehicle.query.filter_by(vehicle_number=vehicle_number).first():
            return jsonify({"type": "failure", "message": "Vehicle with this number already exists"}), 409
        # Check if device exists
        if not Device.query.get(device_id):
            return jsonify({"type": "failure", "message": "Device not found"}), 404
        permits=Permit.query.all()
        names=[]
        for i in permits :
            name=Permit.query.filter_by(permit_name=i.permit_name).first()
            if name:
                names.append(i.permit_name)
        for i in permit_names:
            if i  not in names:
                return ("Permits name is not defined!!!")
        # Create new Vehicle instance
        new_vehicle = Vehicle(
            vehicle_number=vehicle_number,
            engine_number=engine_number,
            chassis_number=chassis_number,
            vehicle_status=vehicle_status,
            company_id=company_id,
            device_id=device_id,
            permits=permit_names
        )
        db.session.add(new_vehicle)
        db.session.commit()
        logger.info(f"Vehicle created: id={new_vehicle.vehicle_id}, by user_id={user_id}")
        return jsonify(
            {
                "type": "success",
                "message": "Vehicle created successfully",
                "vehicle_id": new_vehicle.vehicle_id
            }
        ), 201
    except Exception as e:
        print(e)
        db.session.rollback()
        return jsonify({"message": "Something went wrong", "type": "failure", "error": str(e)}), 400

# @app.route(url+"/vehicles/all", methods=['GET'])
# @swag_from(swagger_loc+"/vehicle/vehicle_list.yml")
# @authorize(["subuser", "admin","customeradmin"])
# def get_all_vehicles():
#     vehicles = Vehicle.query.all()
#     vehicle_list = [{
#         "vehicle_id": v.vehicle_id,
#         "vehicle_number": v.vehicle_number,
#         "engine_number": v.engine_number,
#         "chassis_number": v.chassis_number,
#         "vehicle_status":v.vehicle_status,
#         "company_id": v.company_id,
#         "device_id": v.device_id,
#         "permits": v.permits
#     } for v in vehicles]
#     return jsonify(vehicle_list)

@app.route(url + "/vehicles/all", methods=['GET'])
@swag_from(swagger_loc + "/vehicle/vehicle_list.yml")
@authorize(["subuser", "admin", "customeradmin"])
def get_all_vehicles(user_id):
    try:
        # Get the user's company_id
        user = User.query.get(user_id)
        if not user:
            return jsonify({"message": "User not found"}), 404

        # Get all vehicles associated with the user's company
        vehicles = Vehicle.query.filter_by(company_id=user.company_id).all()
        vehicle_ids = [vehicle.vehicle_id for vehicle in vehicles]

        if not vehicle_ids:
            return jsonify({"message": "No vehicles found for this user"}), 404

        # Get all vehicles for those vehicle_ids
        vehicle_list = Vehicle.query.filter(Vehicle.vehicle_id.in_(vehicle_ids)).all()

        response_data = [{
            "vehicle_id": v.vehicle_id,
            "vehicle_number": v.vehicle_number,
            "engine_number": v.engine_number,
            "chassis_number": v.chassis_number,
            "vehicle_status": v.vehicle_status,
            "company_id": v.company_id,
            "device_id": v.device_id,
            "permits": v.permits
        } for v in vehicle_list]

        return jsonify(response_data), 200  # ✅ Moved return statement inside the try block

    except Exception as e:
        logger.error(f"Error fetching vehicles: {e}")
        return jsonify({"message": "Something went wrong"}), 500  # Handle unexpected errors


@app.route(url+"/vehicle/<int:vehicle_id>", methods=['GET'])
@swag_from(swagger_loc+"/vehicle/individualvehicle.yml")
@authorize(["subuser", "admin", "customeradmin"])
def get_vehicle(vehicle_id):
    if vehicle_id <= 0:
        return jsonify({"type": "failure", "message": "Invalid vehicle ID"}), 400

    vehicle = Vehicle.query.get(vehicle_id)
    if not vehicle:
        return jsonify({"type": "failure", "message": "Vehicle not found"}), 404

    return jsonify({
        "vehicle_id": vehicle.vehicle_id,
        "vehicle_number": vehicle.vehicle_number,
        "engine_number": vehicle.engine_number,
        "chassis_number": vehicle.chassis_number,
        "vehicle_status": vehicle.vehicle_status,
        "company_id": vehicle.company_id,
        "device_id": vehicle.device_id,
        "permits": vehicle.permits if vehicle.permits else []
    })

@app.route(url+"/vehicle/update/<int:vehicle_id>", methods=['PUT'])
@swag_from(swagger_loc+"/vehicle/vehicle_update.yml")
@authorize(["subuser", "admin","customeradmin"])
def update_vehicle(vehicle_id,user_id):

    try:
        data = request.get_json()
        vehicle = Vehicle.query.get(vehicle_id)
        if not vehicle:
            return jsonify({"type": "failure", "message": "Vehicle not found"}), 404

        vehicle.vehicle_number = data.get('vehicle_number', vehicle.vehicle_number)
        vehicle.engine_number = data.get('engine_number', vehicle.engine_number)
        vehicle.chassis_number = data.get('chassis_number', vehicle.chassis_number)
        vehicle.vehicle_status=data.get('vehicle_status',vehicle.vehicle_status)
        vehicle.company_id = data.get('company_id', vehicle.company_id)
        vehicle.device_id = data.get('device_id', vehicle.device_id)
        vehicle.permits = data.get('permit_name', vehicle.permits)

        db.session.commit()
        logger.info(f"Vehicle updated: id={vehicle.vehicle_id}, by user_id={user_id}")
        return jsonify({"type": "success", "message": "Vehicle updated successfully"})
    except Exception as e:
        db.session.rollback()
        return jsonify({"message": "Something went wrong", "type": "failure", "error": str(e)}), 400

@app.route(url+"/vehicle/delete/<int:vehicle_id>", methods=['DELETE'])
@swag_from(swagger_loc+"/vehicle/vehicle_delete.yml")
@authorize(["subuser", "admin","customeradmin"])
def delete_vehicle(vehicle_id,user_id):

    try:
        vehicle = Vehicle.query.get(vehicle_id)
        if not vehicle:
            return jsonify({"type": "failure", "message": "Vehicle not found"}), 404

        db.session.delete(vehicle)
        db.session.commit()
        logger.info(f"Vehicle deleted: id={vehicle_id}, by user_id={user_id}")
        return jsonify({"type": "success", "message": "Vehicle deleted successfully"})
    except Exception as e:
        db.session.rollback()
        return jsonify({"message": "Something went wrong", "type": "failure", "error": str(e)}), 400

@swag_from(swagger_loc + "/vehicle/vehicle_bulk_import.yml")
@app.route(url + "/vehicle/bulk_import", methods=['POST'])
def bulk_import_vehicles():
    try:
        if "file" not in request.files:
            return jsonify({"type": "failure", "message": "No file uploaded"}), 400

        file = request.files["file"]
        if file.filename == "":
            return jsonify({"type": "failure", "message": "No selected file"}), 400

        df = pd.read_excel(file)
        df.columns = [col.strip().lower() for col in df.columns]

        column_mapping = {
            "vehicle number": "vehicle_number",
            "imei number": "imei_number",
            "iccid number": "iccid_number",
            "sim1": "sim1",
            "sim2": "sim2",
            "engine number": "engine_number",
            "chassis number": "chassis_number",
            "vehicle status": "vehicle_status"
        }

        df.rename(columns=column_mapping, inplace=True)

        required_columns = ["vehicle_number", "imei_number", "iccid_number", "engine_number", "chassis_number"]
        for col in required_columns:
            if col not in df.columns:
                return jsonify({
                    "type": "failure",
                    "message": f"Missing required column: {col}",
                    "available_columns": list(df.columns)
                }), 400

        inserted = 0
        updated = 0
        skipped = []

        for idx, row in df.iterrows():
            try:
                vehicle_number = str(row["vehicle_number"]).strip()
                imei_number = str(row["imei_number"]).strip()
                iccid_number = str(row["iccid_number"]).strip()
                engine_number = str(row["engine_number"]).strip()
                chassis_number = str(row["chassis_number"]).strip()
                vehicle_status = str(row["vehicle_status"]).strip() if pd.notna(row.get("vehicle_status")) else "use"
                sim1 = str(row["sim1"]).strip() if pd.notna(row.get("sim1")) else None
                sim2 = str(row["sim2"]).strip() if pd.notna(row.get("sim2")) else None

                existing_vehicle = Vehicle.query.filter_by(vehicle_number=vehicle_number).first()

                # Update existing vehicle
                if existing_vehicle:
                    existing_vehicle.engine_number = engine_number
                    existing_vehicle.chassis_number = chassis_number
                    existing_vehicle.vehicle_status = vehicle_status
                    updated += 1
                    continue

                # Create or get device
                device = Device.query.filter_by(imei_number=imei_number).first()
                if not device:
                    device = Device(
                        imei_number=imei_number,
                        iccid_number=iccid_number,
                        sim1=sim1,
                        sim2=sim2
                    )
                    db.session.add(device)
                    db.session.flush()

                company_id = 1  # Replace with dynamic logic if needed

                vehicle = Vehicle(
                    vehicle_number=vehicle_number,
                    engine_number=engine_number,
                    chassis_number=chassis_number,
                    vehicle_status=vehicle_status,
                    device_id=device.device_id,
                    company_id=company_id
                )

                db.session.add(vehicle)
                inserted += 1

            except Exception as ve:
                logger.error(f"Error processing row {idx + 2}: {ve}")
                skipped.append({"row": idx + 2, "reason": str(ve)})

        if inserted + updated > 0:
            db.session.commit()
            return jsonify({
                "type": "success",
                "message": f"{inserted} vehicles inserted, {updated} updated, {len(skipped)} skipped",
                "skipped": skipped
            }), 201
        else:
            return jsonify({
                "type": "failure",
                "message": "No valid vehicles inserted or updated",
                "skipped": skipped
            }), 400

    except Exception as e:
        db.session.rollback()
        logger.error(f"Unexpected error during bulk import: {e}")
        return jsonify({
            "type": "failure",
            "message": "Error in import",
            "error": str(e)
        }), 500
