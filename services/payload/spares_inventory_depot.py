from flask import request, jsonify
from flasgger import swag_from
from services import app, db, logger
from services.models.models import Spares_Inventory_Depot,SparesCategory,Depot_Master
from services.payload.user import swagger_loc
from utils.auth import authorize
from datetime import datetime

url = app.config['API_URL']


# Create Spare Inventory Entry
from sqlalchemy.exc import IntegrityError


# Create Spare Inventory Entry
@app.route(url+"/spares_inventory/create", methods=["POST"])
@swag_from(swagger_loc + "/spares_inventory/create.yml")
@authorize(["subuser", "admin", "customeradmin"])
def create_spare_inventory(user_id, *args):
    try:
        data = request.get_json()
        spare_name = data.get('spare_name')
        category_id = data.get('spares_category_master_category_id')
        depot_id = data.get('depot_master_depot_id')

        if not spare_name or not category_id or not depot_id:
            return jsonify({
                               "message": "Spare_name, Spares_Category_Master_Category_id, and Depot_master_Depot_id are required"}), 400

        # Check if category_id exists in spares_category
        category_exists = db.session.query(SparesCategory).filter_by(category_id=category_id).first()
        if not category_exists:
            return jsonify({"message": f"Invalid spares_category_master_category_id: {category_id}"}), 400

        # Check if depot_id exists in depot_master
        depot_exists = db.session.query(Depot_Master).filter_by(depot_id=depot_id).first()
        if not depot_exists:
            return jsonify({"message": f"Invalid depot_master_depot_id: {depot_id}"}), 400

        new_spare = Spares_Inventory_Depot(
            spare_name=spare_name,
            part_number=data.get('part_number'),
            make=data.get('make'),
            model=data.get('model'),
            quanity_available=data.get('quanity_available', 0),
            unit_price=data.get('unit_price', 0.0),
            reorder_level=data.get('reorder_level', 0),
            last_updated=datetime.utcnow(),
            spares_category_master_category_id=category_id,

            depot_master_depot_id=depot_id
        )

        db.session.add(new_spare)
        db.session.commit()
        logger.info(f"Spare created: id={new_spare.spare_id}, by user_id={user_id}")

        return jsonify({
            "message": "Spare inventory created successfully",
            "Spare_id": new_spare.spare_id
        }), 201

    except IntegrityError as e:
        db.session.rollback()
        logger.error(f"Integrity error: {e}")
        return jsonify({"message": "Foreign key constraint failed. Ensure category_id and depot_id exist.",
                        "type": "failure"}), 400

    except Exception as e:
        db.session.rollback()
        logger.error(f"Error creating spare: {e}")
        return jsonify({"message": "Something went wrong", "type": "failure"}), 500


# Get All Spare Inventory
@app.route(url+"/spares_inventory/getall", methods=["GET"])
@swag_from(swagger_loc + "/spares_inventory/get_all.yml")
@authorize(["subuser", "admin", "customeradmin"])
def get_all_spares(user_id, *args):
    try:
        spares = Spares_Inventory_Depot.query.all()
        spares_list = [{
            "spare_id": spare.spare_id,
            "spare_name": spare.spare_name,
            "part_number": spare.part_number,
            "make": spare.make,
            "model": spare.model,
            "quanity_available": spare.quanity_available,
            "unit_price": str(spare.unit_price),
            "reorder_level": spare.reorder_level,
            "last_updated": spare.last_updated.strftime("%Y-%m-%d %H:%M:%S"),
            "spares_category_master_category_id": spare.spares_category_master_category_id,
            "depot_master_depot_id": spare.depot_master_depot_id
        } for spare in spares]

        return jsonify(spares_list), 200
    except Exception as e:
        logger.error(f"Error fetching spares: {e}")
        return jsonify({"message": "Something went wrong", "type": "failure"}), 400


# Get Spare by ID
@app.route(url+"/spares_inventory/get_byid/<int:spare_id>", methods=["GET"])
@swag_from(swagger_loc + "/spares_inventory/get_by_id.yml")
@authorize(["subuser", "admin", "customeradmin"])
def get_spare(spare_id, user_id, *args):
    try:
        spare = Spares_Inventory_Depot.query.get_or_404(spare_id)
        spare_data = {
            "spare_id": spare.spare_id,
            "spare_name": spare.spare_name,
            "part_number": spare.part_number,
            "make": spare.make,
            "model": spare.model,
            "quanity_available": spare.quanity_available,
            "unit_price": str(spare.unit_price),
            "reorder_level": spare.reorder_level,
            "last_updated": spare.last_updated.strftime("%Y-%m-%d %H:%M:%S"),
            "spares_category_master_category_id": spare.spares_category_master_category_id,  # ✅ Fixed case
            "depot_master_depot_id": spare.depot_master_depot_id
        }
        return jsonify(spare_data), 200
    except Exception as e:
        logger.error(f"Error fetching spare: {e}")
        return jsonify({"message": "Spare not found", "type": "failure"}), 404


@app.route(url+"/spares_inventory/update/<int:spare_id>", methods=["PUT"])
@swag_from(swagger_loc + "/spares_inventory/update.yml")
@authorize(["subuser", "admin", "customeradmin"])
def update_spare(spare_id, user_id, *args):
    try:
        data = request.get_json()
        spare = Spares_Inventory_Depot.query.get_or_404(spare_id)

        spare.spare_name = data.get("spare_name", spare.spare_name)
        spare.part_number = data.get("part_number", spare.part_number)
        spare.make = data.get("make", spare.make)
        spare.model = data.get("model", spare.model)
        spare.quanity_available = data.get("quanity_available", spare.quanity_available)  # ✅ Fixed
        spare.unit_price = data.get("unit_price", spare.unit_price)
        spare.reorder_level = data.get("reorder_level", spare.reorder_level)
        spare.last_updated = datetime.utcnow()

        db.session.commit()
        logger.info(f"Spare updated: id={spare.spare_id}, by user_id={user_id}")

        return jsonify({"message": "spares_inventory updated successfully", "spare_id": spare.spare_id}), 200
    except Exception as e:
        logger.error(f"Error updating spare: {e}")
        db.session.rollback()
        return jsonify({"message": "Something went wrong", "type": "failure"}), 500

# Delete Spare Inventory Entry
@app.route(url+"/spares_inventory/delete/<int:spare_id>", methods=["DELETE"])
@swag_from(swagger_loc + "/spares_inventory/delete.yml")
@authorize(["subuser", "admin", "customeradmin"])
def delete_spare(spare_id, user_id, *args):
    try:
        spare = Spares_Inventory_Depot.query.get_or_404(spare_id)
        db.session.delete(spare)
        db.session.commit()
        logger.info(f"Spare deleted: id={spare_id}, by user_id={user_id}")
        return jsonify({"message": "spares_inventory deleted successfully"}), 200
    except Exception as e:
        logger.error(f"Error deleting spare: {e}")
        db.session.rollback()
        return jsonify({"message": "Something went wrong", "type": "failure"}), 500