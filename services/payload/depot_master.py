from flask import request, jsonify
from flasgger import swag_from
from services import app, db, logger
from services.models.models import Depot_Master, Company
from services.payload.user import swagger_loc
from utils.auth import authorize

url = app.config['API_URL']


# Create Depot
@app.route(url + "/depots/create_depot", methods=["POST"])
@swag_from(swagger_loc + "/depot_master/create_depot.yml")
@authorize(["subuser", "admin", "customeradmin"])
def create_depot(user_id, *args):
    try:
        data = request.get_json()
        depot_name = data.get('depot_name')
        eso_name = data.get('eso_name')
        eso_number = data.get('eso_number')
        company_id = data.get('company_id')

        if not depot_name or not company_id:
            return jsonify({"message": "Depot_Name and company_id are required"}), 400

        # Check if the company exists
        company = Company.query.get(company_id)
        if not company:
            return jsonify({"message": "Company not found", "type": "failure"}), 400

        new_depot = Depot_Master(
            depot_name=depot_name,
            address=data.get('address'),
            eso_name=eso_name,
            eso_number=eso_number,
            company_id=company_id
        )
        db.session.add(new_depot)
        db.session.commit()
        logger.info(f"Depot created: id={new_depot.depot_id}, by user_id={user_id}")

        return jsonify({
            "message": "Depot created successfully",
            "Depot_id": new_depot.depot_id
        }), 201

    except Exception as e:
        logger.error(f"Error creating depot: {e}")
        db.session.rollback()
        return jsonify({"message": "Something went wrong", "type": "failure"}), 500


# Get All Depots
@app.route(url + "/depots/get_depots", methods=["GET"])
@swag_from(swagger_loc + "/depot_master/get_depots.yml")
@authorize(["subuser", "admin", "customeradmin"])
def get_depots(user_id, *args):
    try:
        depots = Depot_Master.query.all()
        depots_list = [{
            "depot_id": depot.depot_id,
            "depot_name": depot.depot_name,
            "address": depot.address,
            "eso_name":depot.eso_name,
            "eso_number":depot.eso_number,
            "company_id": depot.company_id
        } for depot in depots]

        return jsonify(depots_list), 200

    except Exception as e:
        logger.error(f"Error getting depots: {e}")
        return jsonify({"message": "Something went wrong", "type": "failure"}), 400


# Get Depot by ID
@app.route(url + "/depots/get_depot/<int:depot_id>", methods=["GET"])
@swag_from(swagger_loc + "/depot_master/get_depot_by_id.yml")
@authorize(["subuser", "admin", "customeradmin"])
def get_depot(depot_id, user_id, *args):
    try:
        depot = Depot_Master.query.get_or_404(depot_id)
        depot_data = {
            "depot_id": depot.depot_id,
            "depot_name": depot.depot_name,
            "address": depot.address,
            "eso_name": depot.eso_name,
            "eso_number": depot.eso_number,
            "company_id": depot.company_id
        }
        return jsonify(depot_data), 200

    except Exception as e:
        logger.error(f"Error fetching depot: {e}")
        return jsonify({"message": "Depot not found", "type": "failure"}), 404


# Update Depot
@app.route(url + "/depots/update_depot/<int:depot_id>", methods=["PUT"])
@swag_from(swagger_loc + "/depot_master/update_depot.yml")
@authorize(["subuser", "admin", "customeradmin"])
def update_depot(depot_id, user_id, *args):
    try:
        data = request.get_json()
        depot = Depot_Master.query.get_or_404(depot_id)

        if not data.get("depot_name"):
            return jsonify({"message": "Depot_Name is required"}), 400

        depot.depot_name = data.get("depot_name", depot.depot_name)
        depot.address = data.get("address", depot.address)
        depot.eso_name=data.get("eso_name",depot.eso_name)
        depot.eso_number=data.get("eso_number",depot.eso_number)
        # If updating the company, check if the provided company exists
        new_company_id = data.get("company_company_id")
        if new_company_id:
            company = Company.query.get(new_company_id)
            if not company:
                return jsonify({"message": "Company not found", "type": "failure"}), 400
            depot.company_id = new_company_id

        db.session.commit()
        logger.info(f"Depot updated: id={depot.depot_id}, by user_id={user_id}")

        return jsonify({
            "message": "Depot updated successfully",
            "Depot_id": depot.depot_id
        }), 200

    except Exception as e:
        logger.error(f"Error updating depot: {e}")
        db.session.rollback()
        return jsonify({"message": "Something went wrong", "type": "failure"}), 500


# Delete Depot
@app.route(url + "/depots/del_depot/<int:depot_id>", methods=["DELETE"])
@swag_from(swagger_loc + "/depot_master/del_depot.yml")
@authorize(["subuser", "admin", "customeradmin"])
def delete_depot(depot_id, user_id, *args):
    try:
        depot = Depot_Master.query.get_or_404(depot_id)
        db.session.delete(depot)
        db.session.commit()
        logger.info(f"Depot deleted: id={depot_id}, by user_id={user_id}")

        return jsonify({"message": "Depot deleted successfully"}), 200

    except Exception as e:
        logger.error(f"Error deleting depot: {e}")
        db.session.rollback()
        return jsonify({"message": "Something went wrong", "type": "failure"}), 500