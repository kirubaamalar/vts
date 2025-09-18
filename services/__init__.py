from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flasgger import Swagger

app = Flask(__name__, instance_relative_config=False)
app.url_map.strict_slashes = False
app.config.from_object('config.config.Config')
db = SQLAlchemy()
from services.logger import setup_db_logger
app.config['SWAGGER'] = {
    'title': 'tasmac',
    'uiversion': 2
}
swagger = Swagger(app)

logger=setup_db_logger(app)

def create_app():
    """Construct the core application."""
    db.init_app(app)

    with app.app_context():

        from services.models import models

        from services.payload import user,device,company,vehicle,role,permission,role_permissions,routes,vehicle_routes,rc,fc,insurance,puc,location,geofence,permit,vehicle_type,map_vehicle_type,depot_master,spares_inventory_depot,spares_vehicle_mapping,locationbulkimport,spares_category,spare_replacement,driver_details,modules,submodule,tripdetails,alerts,alert_read_status,vehicle_groups
        # Initialize Global db
        db.create_all()
        #from services.models import defaultdatabasevalue
        return app