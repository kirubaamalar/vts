from flask import request, jsonify
from flasgger import swag_from
from services.models.models import SparesCategory
from services import db, app ,logger
from utils.auth import authorize

swagger_loc=app.config['SWAGGER_LOC']
url=app.config['API_URL']
@app.route(url+"/spare/create", methods=['POST'])
@swag_from(swagger_loc + "/spares_category/spares_category.yml")
@authorize(["admin"])
def create_spares_category(user_id):
    try:
        data = request.get_json()

        category_name = data.get('category_name')
        if not category_name:
            return jsonify({
                "type": "failure",
                "message": "Category name is required"
            }), 400

        new_spares_category = SparesCategory(category_name=category_name)
        db.session.add(new_spares_category)
        db.session.commit()

        logger.info(f"Spares category created: id={new_spares_category.category_id}, by user_id={user_id}")

        return jsonify({
            "type": "success",
            "message": "Spares category created successfully",
            "category_id": new_spares_category.category_id
        }), 201

    except Exception as e:
        db.session.rollback()
        logger.error(f"Error creating spares category: {str(e)}")
        return jsonify({
            "type": "failure",
            "message": "Something went wrong",
            "error": str(e)
        }), 400

@app.route(url+"/spare/update/<int:category_id>", methods=['PUT'])
@swag_from(swagger_loc + "/spares_category/update_spares_category.yml")
@authorize(["admin"])
def update_spares_category(user_id, category_id):
    try:
        data = request.get_json()
        category_name = data.get('category_name')

        if not category_name:
            return jsonify({
                "type": "failure",
                "message": "Category name is required"
            }), 400

        spares_category = SparesCategory.query.get(category_id)
        if not spares_category:
            return jsonify({
                "type": "failure",
                "message": "Spares category not found"
            }), 404

        spares_category.category_name = category_name
        db.session.commit()

        logger.info(f"Spares category updated: id={category_id}, by user_id={user_id}")

        return jsonify({
            "type": "success",
            "message": "Spares category updated successfully",
            "category_id": category_id
        }), 200

    except Exception as e:
        db.session.rollback()
        logger.error(f"Error updating spares category: {str(e)}")
        return jsonify({
            "type": "failure",
            "message": "Something went wrong",
            "error": str(e)
        }), 400


@app.route(url+"/spare/delete/<int:category_id>", methods=['DELETE'])
@swag_from(swagger_loc + "/spares_category/delete_spares_category.yml")
@authorize(["admin"])
def delete_spares_category(user_id, category_id):
    try:
        spares_category = SparesCategory.query.get(category_id)
        if not spares_category:
            return jsonify({
                "type": "failure",
                "message": "Spares category not found"
            }), 404

        db.session.delete(spares_category)
        db.session.commit()

        logger.info(f"Spares category deleted: id={category_id}, by user_id={user_id}")

        return jsonify({
            "type": "success",
            "message": "Spares category deleted successfully"
        }), 200

    except Exception as e:
        db.session.rollback()
        logger.error(f"Error deleting spares category: {str(e)}")
        return jsonify({
            "type": "failure",
            "message": "Something went wrong",
            "error": str(e)
        }), 400


@app.route(url+"/spare/<int:category_id>", methods=['GET'])
@swag_from(swagger_loc + "/spares_category/get_spares_category.yml")
@authorize(["admin", "user"])
def get_spares_category_by_id(user_id, category_id):
    try:
        spares_category = SparesCategory.query.get(category_id)
        if not spares_category:
            return jsonify({
                "type": "failure",
                "message": "Spares category not found"
            }), 404

        return jsonify({
            "type": "success",
            "message": "Spares category retrieved successfully",
            "data": {
                "category_id": spares_category.category_id,
                "category_name": spares_category.category_name
            }
        }), 200

    except Exception as e:
        logger.error(f"Error retrieving spares category: {str(e)}")
        return jsonify({
            "type": "failure",
            "message": "Something went wrong",
            "error": str(e)
        }), 400


@app.route(url+"/spare/all", methods=['GET'])
@swag_from(swagger_loc + "/spares_category/get_all_spares_category.yml")
@authorize(["admin", "user"])
def get_all_spares_categories(user_id):
    try:
        spares_categories = SparesCategory.query.all()
        if not spares_categories:
            return jsonify({
                "type": "failure",
                "message": "No spares categories found"
            }), 404

        return jsonify({
            "type": "success",
            "message": "Spares categories retrieved successfully",
            "data": [
                {"category_id": cat.category_id, "category_name": cat.category_name}
                for cat in spares_categories
            ]
        }), 200

    except Exception as e:
        logger.error(f"Error retrieving spares categories: {str(e)}")
        return jsonify({
            "type": "failure",
            "message": "Something went wrong",
            "error": str(e)
        }), 400


