from flasgger import swag_from
from flask_jwt_extended import jwt_required,get_jwt_identity

from services import app,db
from flask import request,jsonify
from services.models.models import User, Role, Permission, Role_Permission, Company, Vehicle, TrackingData
from services import logger


from services.payload.user import swagger_loc
from utils.auth import authorize

url=app.config['API_URL']
@app.route(url+"/company/create", methods=['POST'])
@swag_from(swagger_loc+"/company/create_company.yml")
@authorize(["subuser", "admin"])
def create_company(user_id):
    try:
        data = request.get_json()
        company_name = data['company_name']
        company_address = data['company_address']
        contact_name = data['contact_name']
        contact_number = data['contact_number']

        if Company.query.filter_by(company_name=company_name).first():
            return jsonify({"type": "failure", "message": "Company name already exists"}), 409

        new_company = Company(
            company_name=company_name,
            company_address=company_address,
            contact_name=contact_name,
            contact_number=contact_number
        )

        db.session.add(new_company)
        db.session.commit()
        logger.info(f"Company Created  ID:{new_company.company_id} accessed_by:{user_id}  ")
        return jsonify({"type": "success", "message": "Company created successfully", "company_id": new_company.company_id}), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({"message": "Something Went Wrong!!!", "type": "failure"}), 400

@app.route(url+"/company/all", methods=['GET'])
@swag_from(swagger_loc+"/company/getall_company.yml")
@authorize(["subuser", "admin"])
def get_all_companies(user_id):
  try:
    companies = Company.query.all()
    company_list = []

    for company in companies:
                company_data = {
                    'company_id': company.company_id,
                    'company_name': company.company_name,
                    'company_address': company.company_address,
                    'contact_name': company.contact_name,
                    'contact_number': company.contact_number,
                    'created_on': company.created_on,
                }
                company_list.append(company_data)

    return jsonify({"type": "success", "companies": company_list}), 200

  except Exception as e:
   return jsonify({"message": "Something Went Wrong!!!", "type": "failure"}), 400

@app.route(url+"/company/update/<int:company_id>", methods=['PUT'])
@swag_from(swagger_loc+"/company/update_company.yml")
@authorize(["subuser", "admin"])
def update_company(user_id,company_id):
    try:
        data = request.get_json()
        company = Company.query.get(company_id)

        if not company:
            return jsonify({"type": "failure", "message": "Company not found"}), 404

        company_name = data.get('company_name', company.company_name)
        company_address = data.get('company_address', company.company_address)
        contact_name = data.get('contact_name', company.contact_name)
        contact_number = data.get('contact_number', company.contact_number)

        company.company_name = company_name
        company.company_address = company_address
        company.contact_name = contact_name
        company.contact_number = contact_number

        db.session.commit()
        logger.info(f"Company Updated  ID:{company.company_id} accessed_by:{user_id}  ")
        return jsonify({"type": "success", "message": "Company updated successfully", "company_id": company.company_id}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({"message": "Something Went Wrong!!!", "type": "failure"}), 400

@app.route(url+"/company/delete/<int:company_id>", methods=['DELETE'])
@swag_from(swagger_loc+"/company/delete_company.yml")
@authorize(["subuser", "admin"])
def delete_company(company_id,user_id):
    try:
        company = Company.query.get(company_id)

        if not company:
            return jsonify({"type": "failure", "message": "Company not found"}), 404

        db.session.delete(company)
        db.session.commit()
        logger.info(f"Company Deleted  ID:{company.company_id} accessed_by:{user_id}  ")
        return jsonify({"type": "success", "message": "Company deleted successfully"}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({"message": "Something Went Wrong!!!", "type": "failure"}), 400

#Get by company ID
@app.route(url+"/company/getById/<int:company_id>", methods=['GET'])
@swag_from(swagger_loc+"/company/get_company_by_id.yml")
@authorize(["subuser", "admin"])
def get_company_by_id(user_id,company_id):
    try:
        company = Company.query.get(company_id)

        if not company:
            return jsonify({"message": "Company not found", "type": "failure"}), 404

        company_data = {
            'company_id': company.company_id,
            'company_name': company.company_name,
            'company_address': company.company_address,
            'contact_name': company.contact_name,
            'contact_number': company.contact_number,
            'created_on': company.created_on.strftime('%Y-%m-%d %H:%M:%S') if company.created_on else None
        }

        return jsonify({"type": "success", "company": company_data}), 200

    except Exception as e:
        return jsonify({"message": "Something Went Wrong!!!", "type": "failure"}), 500
