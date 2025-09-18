from datetime import datetime
from flasgger import swag_from
from flask_jwt_extended import jwt_required,get_jwt_identity
from services import app,db
from flask import request,jsonify
from services import logger
from services.models.models import DriverDetails,User,Company,Role
from services.payload.user import swagger_loc
from utils.auth import authorize
import bcrypt

url = app.config['API_URL']
@app.route(url + "/driver/create", methods=['POST'])
@swag_from(swagger_loc + "/driver_details/create_driver.yml")
@authorize(["subuser", "admin"])
def create_driver(user_id):
    try:
        user=User.query.filter_by(user_id=user_id).first()

        data = request.get_json()
        driver_name = data['driver_name']
        address = data.get('address', None)
        employee_id = data['employee_id']
        contact_number=data['contact_number']
        dob = datetime.strptime(data['dob'], '%Y-%m-%d').date()  # Ensure correct date format
        license_number = data['license_number']
        license_exp_date = datetime.strptime(data['license_exp_date'], '%Y-%m-%d').date()

        if DriverDetails.query.filter_by(employee_id=employee_id).first():
            return jsonify({"type": "failure", "message": "Employee ID already exists"}), 409

        if DriverDetails.query.filter_by(license_number=license_number).first():
            return jsonify({"type": "failure", "message": "License number already exists"}), 409

        # Encrypt password using bcrypt
        plain_password = "test"
        hashed_password = bcrypt.hashpw(plain_password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

        new_user=User(
            company_id=user.company_id,
            role_id=Role.query.filter_by(role_name='Driver').first().role_id,
            username=driver_name,
            password=hashed_password  # Save encrypted password
        )
        db.session.add(new_user)
        db.session.commit()
        new_driver = DriverDetails(
            driver_name=driver_name,
            address=address,
            employee_id=employee_id,
            dob=dob,
            license_number=license_number,
            license_exp_date=license_exp_date,
            contact_number=contact_number
        )

        db.session.add(new_driver)
        db.session.commit()
        logger.info(f"Driver Created ID:{new_driver.driver_id} accessed_by:{user_id}")
        return jsonify(
            {"type": "success", "message": "Driver created successfully", "driver_id": new_driver.driver_id}), 201

    except Exception as e:
        db.session.rollback()
        logger.error(f"Error creating driver: {str(e)}")
        return jsonify({"message": "Something Went Wrong!!!", "type": "failure"}), 400


#Get All method
@app.route(url + "/driver/all", methods=['GET'])
@swag_from(swagger_loc + "/driver_details/getall_driver.yml")
@authorize(["subuser", "admin"])
def get_all_drivers(user_id):
    try:
        drivers = DriverDetails.query.all()
        driver_list = []

        for driver in drivers:
            driver_data = {
                'driver_id': driver.driver_id,
                'driver_name': driver.driver_name,
                'address': driver.address,
                'employee_id': driver.employee_id,
                'dob': driver.dob.strftime('%Y-%m-%d'),  # Format date as string
                'license_number': driver.license_number,
                'license_exp_date': driver.license_exp_date.strftime('%Y-%m-%d'),
                'contact_number': driver.contact_number
            }
            driver_list.append(driver_data)

        return jsonify({"type": "success", "drivers": driver_list}), 200

    except Exception as e:
        logger.error(f"Error fetching drivers: {str(e)}")
        return jsonify({"message": "Something Went Wrong!!!", "type": "failure"}), 400

#get by id
@app.route(url + "/driver/getById/<int:driver_id>", methods=['GET'])
@swag_from(swagger_loc + "/driver_details/get_driver_by_id.yml")
@authorize(["subuser", "admin"])
def get_driver_by_id(user_id, driver_id):
    try:
        driver = DriverDetails.query.get(driver_id)

        if not driver:
            return jsonify({"message": "Driver not found", "type": "failure"}), 404

        driver_data = {
            'driver_id': driver.driver_id,
            'driver_name': driver.driver_name,
            'address': driver.address,
            'employee_id': driver.employee_id,
            'dob': driver.dob.strftime('%Y-%m-%d') if driver.dob else None,
            'license_number': driver.license_number,
            'license_exp_date': driver.license_exp_date.strftime('%Y-%m-%d') if driver.license_exp_date else None,
            'contact_number': driver.contact_number
        }

        return jsonify({"type": "success", "driver": driver_data}), 200

    except Exception as e:
        logger.error(f"Error fetching driver by ID: {str(e)}")
        return jsonify({"message": "Something Went Wrong!!!", "type": "failure"}), 500


#Delete Method
@app.route(url + "/driver/delete/<int:driver_id>", methods=['DELETE'])
@swag_from(swagger_loc + "/driver_details/delete_driver.yml")
@authorize(["subuser", "admin"])
def delete_driver(driver_id, user_id):
    try:
        driver = DriverDetails.query.get(driver_id)

        if not driver:
            return jsonify({"type": "failure", "message": "Driver not found"}), 404

        db.session.delete(driver)
        db.session.commit()
        logger.info(f"Driver Deleted ID:{driver.driver_id} accessed_by:{user_id}")

        return jsonify({"type": "success", "message": "Driver deleted successfully"}), 200

    except Exception as e:
        db.session.rollback()
        logger.error(f"Error deleting driver: {str(e)}")
        return jsonify({"message": "Something Went Wrong!!!", "type": "failure"}), 400

#Update Method
@app.route(url + "/driver/update/<int:driver_id>", methods=['PUT'])
@swag_from(swagger_loc + "/driver_details/update_driver.yml")
@authorize(["subuser", "admin"])
def update_driver(user_id, driver_id):
    try:
        data = request.get_json()
        driver = DriverDetails.query.get(driver_id)

        if not driver:
            return jsonify({"type": "failure", "message": "Driver not found"}), 404

        driver_name = data.get('driver_name', driver.driver_name)
        contact_number = data.get('contact_number',driver.contact_number)
        address = data.get('address', driver.address)
        employee_id = data.get('employee_id', driver.employee_id)
        dob = datetime.strptime(data['dob'], '%Y-%m-%d').date() if 'dob' in data else driver.dob
        license_number = data.get('license_number', driver.license_number)
        license_exp_date = datetime.strptime(data['license_exp_date'],
                                             '%Y-%m-%d').date() if 'license_exp_date' in data else driver.license_exp_date

        driver.driver_name = driver_name
        driver.address = address
        driver.employee_id = employee_id
        driver.dob = dob
        driver.license_number = license_number
        driver.license_exp_date = license_exp_date
        driver.contact_number = contact_number

        db.session.commit()
        logger.info(f"Driver Updated ID:{driver.driver_id} accessed_by:{user_id}")

        return jsonify(
            {"type": "success", "message": "Driver updated successfully", "driver_id": driver.driver_id}), 200

    except Exception as e:
        db.session.rollback()
        logger.error(f"Error updating driver: {str(e)}")
        return jsonify({"message": "Something Went Wrong!!!", "type": "failure"}), 400
