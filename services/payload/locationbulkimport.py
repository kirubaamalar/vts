import pandas as pd
from flask import request, jsonify
from services.models.models import Location
from services import db, app, logger
from flasgger import swag_from

swagger_loc=app.config['SWAGGER_LOC']
url = app.config['API_URL']

@swag_from(swagger_loc+"/location/location_bulk_import.yml")
@app.route(url + "/location/location_bulk_import", methods=['POST'])
def upload_location():
    try:
        if "file" not in request.files:
            return jsonify({"message": "No file part", "type": "failure"}), 400

        file = request.files["file"]
        if file.filename == "":
            return jsonify({"message": "No selected file", "type": "failure"}), 400

        # Read the Excel file without saving it to disk
        df = pd.read_excel(file)

        # Column mapping from Excel to database fields
        column_mapping = {
            "Location Name": "name",
            "Location Code": "location_code",
            "Latitude": "lat",
            "Longitude": "long",
            "Category": "category"  # Optional
        }

        # Rename columns to match the model fields
        df.rename(columns=column_mapping, inplace=True)

        # Required columns
        required_columns = ["name", "lat", "long", "location_code"]

        # Validate missing required columns
        for col in required_columns:
            if col not in df.columns:
                return jsonify({"message": f"Missing required column: {col}", "type": "failure"}), 400

        valid_rows = 0  # Counter for successfully added rows
        skipped_rows = 0  # Counter for skipped rows

        # Validate and insert data
        for index, row in df.iterrows():
            try:
                # Skip rows with any mandatory field missing
                if pd.isna(row["lat"]) or pd.isna(row["long"]) or pd.isna(row["name"]) or pd.isna(row["location_code"]):
                    logger.warning(f"Skipping row {index} due to missing mandatory fields.")
                    skipped_rows += 1
                    continue

                # Convert values to correct types
                lat = float(row["lat"])
                long = float(row["long"])
                name = str(row["name"])
                location_code = int(row["location_code"])
                category = str(row["category"]) if "category" in row and not pd.isna(row["category"]) else None

                # Create and add location object
                new_location = Location(
                    lat=lat,
                    long=long,
                    name=name,
                    location_code=location_code,
                    category=category  # Optional field
                )
                db.session.add(new_location)
                valid_rows += 1

            except Exception as ve:
                logger.error(f"Error processing row {index}: {ve}")

        # Commit only if there are valid rows
        if valid_rows > 0:
            db.session.commit()
            logger.info(f"Locations uploaded successfully. {valid_rows} rows added, {skipped_rows} rows skipped.")
            return jsonify({
                "message": "Locations uploaded successfully",
                "type": "success",
                "rows_added": valid_rows,
                "rows_skipped": skipped_rows
            }), 201
        else:
            logger.warning("No valid rows to upload.")
            return jsonify({
                "message": "No valid rows to upload",
                "type": "failure",
                "rows_skipped": skipped_rows
            }), 400

    except Exception as e:
        db.session.rollback()
        logger.error(f"Unexpected error: {e}")
        return jsonify({"message": "Something went wrong", "type": "failure", "error": str(e)}), 400
