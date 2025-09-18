from flask import request, jsonify
from flasgger import swag_from
from services.models.models import Device, User, Vehicle
from services import db, app
from services import logger
from utils.auth import authorize

swagger_loc=app.config['SWAGGER_LOC']
url=app.config['API_URL']

@app.route(url+"/device/create", methods=['POST'])
@swag_from(swagger_loc+"/device/device_create.yml")
@authorize(["subuser", "admin","customeradmin"])
def create_device(user_id):

    try:
        # Get the incoming JSON data
        data = request.get_json()

        imei_number = data['imei_number']
        iccid_number = data['iccid_number']
        sim1 = data.get('sim1')  # Optional field
        sim2 = data.get('sim2')  # Optional field

        # Check if device with same IMEI or ICCID already exists
        if Device.query.filter_by(imei_number=imei_number).first():
            return jsonify({"type": "failure", "message": "Device with this IMEI number already exists"}), 409
        if Device.query.filter_by(iccid_number=iccid_number).first():
            return jsonify({"type": "failure", "message": "Device with this ICCID number already exists"}), 409

        # Create a new device instance
        new_device = Device(
            imei_number=imei_number,
            iccid_number=iccid_number,
            sim1=sim1,
            sim2=sim2
        )

        # Add to the session and commit to the database
        db.session.add(new_device)
        db.session.commit()

        logger.info(f"device created  id:{new_device.device_id} accessed_by:{user_id}  ")
        return jsonify(
            {"type": "success", "message": "Device created successfully", "device_id": new_device.device_id}), 201

    except Exception as e:
        print(e)
        db.session.rollback()
        return jsonify({"message": "Something went wrong", "type": "failure", "error": str(e)}), 400
#update
@app.route(url+"/device/update/<int:device_id>", methods=['PUT'])
@swag_from(swagger_loc+"/device/device_update.yml")  # Add Swagger documentation
@authorize(["subuser", "admin","customeradmin"])
def update_device(device_id,user_id):

    try:
        # Get the incoming JSON data
        data = request.get_json()

        imei_number = data.get('imei_number')
        iccid_number = data.get('iccid_number')
        sim1 = data.get('sim1')  # Optional field
        sim2 = data.get('sim2')  # Optional field

        # Find the device by device_id
        device = Device.query.get(device_id)
        if not device:
            return jsonify({"type": "failure", "message": "Device not found"}), 404

        # Check if another device with the same IMEI or ICCID exists (except for the current device)
        if imei_number and Device.query.filter_by(imei_number=imei_number).filter(Device.device_id != device_id).first():
            return jsonify({"type": "failure", "message": "Device with this IMEI number already exists"}), 409
        if iccid_number and Device.query.filter_by(iccid_number=iccid_number).filter(Device.device_id != device_id).first():
            return jsonify({"type": "failure", "message": "Device with this ICCID number already exists"}), 409

        # Update the device details
        if imei_number:
            device.imei_number = imei_number
        if iccid_number:
            device.iccid_number = iccid_number
        if sim1 is not None:  # Allow for optional sim1 update
            device.sim1 = sim1
        if sim2 is not None:  # Allow for optional sim2 update
            device.sim2 = sim2

        db.session.commit()
        logger.info(f"device updated  id:{device.device_id} accessed_by:{user_id}  ")
        return jsonify({"type": "success", "message": "Device updated successfully", "device_id": device.device_id}), 200

    except Exception as e:
        print(e)
        db.session.rollback()  # Rollback in case of error
        return jsonify({"message": "Something went wrong", "type": "failure", "error": str(e)}), 400
#delete
@app.route(url+"/device/delete/<int:device_id>", methods=['DELETE'])
@swag_from(swagger_loc+"/device/device_delete.yml")  # Add Swagger documentation
@authorize(["subuser", "admin","customeradmin"])
def delete_device(device_id,user_id):

    try:
        # Find the device by device_id
        device = Device.query.get(device_id)
        if not device:
            return jsonify({"type": "failure", "message": "Device not found"}), 404

        # Delete the device from the database
        db.session.delete(device)
        db.session.commit()

        logger.info(f"device deleted  id:{device_id} accessed_by:{user_id}  ")
        return jsonify({"type": "success", "message": "Device deleted successfully"}), 200

    except Exception as e:
        print(e)
        db.session.rollback()  # Rollback in case of error
        return jsonify({"message": "Something went wrong", "type": "failure", "error": str(e)}), 400



#list of all records
# @app.route(url+"/device/all", methods=['GET'])
# @swag_from(swagger_loc+"/device/device_list.yml")  # Add Swagger documentation
# @authorize(["subuser", "admin","customeradmin"])
# def get_all_devices():
#     try:
#         # Fetch all devices from the database
#         devices = Device.query.all()
#
#         # Check if there are any devices
#         if not devices:
#             return jsonify({"type": "failure", "message": "No devices found"}), 404
#
#         # Convert the list of device objects to a list of dictionaries
#         devices_list = [
#             {
#                 "device_id": device.device_id,
#                 "imei_number": device.imei_number,
#                 "iccid_number": device.iccid_number,
#                 "sim1": device.sim1,
#                 "sim2": device.sim2
#             }
#             for device in devices
#         ]
#         return jsonify({"type": "success", "devices": devices_list}), 200
#
#     except Exception as e:
#         print(e)
#         return jsonify({"message": "Something went wrong", "type": "failure", "error": str(e)}), 400
@app.route(url + "/device/all", methods=['GET'])
@swag_from(swagger_loc + "/device/device_list.yml")  # Add Swagger documentation
@authorize(["subuser", "admin", "customeradmin"])
def get_all_devices(user_id):
    try:
        # Get the user's company_id
        user = User.query.get(user_id)
        if not user:
            return jsonify({"message": "User not found"}), 404

        # Get all vehicles associated with the user's company
        vehicles = Vehicle.query.filter_by(company_id=user.company_id).all()
        device_ids = [vehicle.device_id for vehicle in vehicles if vehicle.device_id is not None]

        if not device_ids:
            return jsonify({"message": "No devices found for this user"}), 404

        # Get all devices associated with these device_ids
        devices = Device.query.filter(Device.device_id.in_(device_ids)).all()

        # Convert the list of device objects to a list of dictionaries
        devices_list = [
            {
                "device_id": device.device_id,
                "imei_number": device.imei_number,
                "iccid_number": device.iccid_number,
                "sim1": device.sim1,
                "sim2": device.sim2
            }
            for device in devices
        ]

        return jsonify({"type": "success", "devices": devices_list}), 200

    except Exception as e:
        logger.error(f"Error fetching devices: {e}")
        return jsonify({"message": "Something went wrong", "type": "failure", "error": str(e)}), 500
