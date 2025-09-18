from services import db
from datetime import datetime, timezone
from sqlalchemy import Float, Integer, String, JSON, TIMESTAMP, ForeignKey, func
import pytz
# Define Indian Standard Time (IST)
ist = pytz.timezone('Asia/Kolkata')
from pytz import timezone


class Company(db.Model):
    __tablename__ = "company"
    __table_args__ = {'extend_existing': True}

    company_id = db.Column(db.Integer, primary_key=True)
    company_name = db.Column(db.String(50), nullable=False, unique=True)
    company_address = db.Column(db.String(255), nullable=False)
    contact_name=db.Column(db.String(255), nullable=False)
    contact_number=db.Column(db.String(255), nullable=False)
    created_on=db.Column(db.DateTime,default=datetime.utcnow)
    #last_active = db.Column(db.DateTime)


class User(db.Model):
    __tablename__ = "user"
    __table_args__ = {'extend_existing': True}
    user_id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), nullable=False, unique=True)
    password = db.Column(db.String(255), nullable=False)
    company_id = db.Column(db.Integer, db.ForeignKey('company.company_id'), nullable=False)
    role_id = db.Column(db.Integer, db.ForeignKey('role.role_id'), nullable=False)
    last_active = db.Column(db.DateTime)
    modified_on = db.Column(db.DateTime)
    modified_by = db.Column(db.Integer)
    contact_number = db.Column(db.String(50), nullable=False, unique=True)
    # failed_attempts = db.Column(db.Integer, default=0, nullable=False)
    # lockout_time = db.Column(db.DateTime, nullable=True)


class Role(db.Model):
    __tablename__ = "role"
    __table_args__ = {'extend_existing': True}
    role_id = db.Column(db.Integer, primary_key=True)
    role_name = db.Column(db.String(50), nullable=False, unique=True)

class Permission(db.Model):
    __tablename__ = "permission"
    __table_args__ = {'extend_existing': True}

    permission_id = db.Column(db.Integer, primary_key=True)
    permission_name = db.Column(db.String(50), nullable=False, unique=True)
    permission_type = db.Column(db.String(255), nullable=False)

class Role_Permission(db.Model):
    __tablename__ = "role_permission"
    __table_args__ = {'extend_existing': True}
    role_permission_id = db.Column(db.Integer, primary_key=True)
    role_id = db.Column(db.Integer,db.ForeignKey('role.role_id'))
    permission_id = db.Column(db.Integer, db.ForeignKey('permission.permission_id'))

class Device(db.Model):
    __tablename__ = "device"
    __table_args__ = {'extend_existing': True}
    device_id = db.Column(db.Integer, primary_key=True)
    imei_number = db.Column(db.String(255), nullable=False)
    iccid_number = db.Column(db.String(255), nullable=False)
    sim1=db.Column(db.String(100))
    sim2=db.Column(db.String(100))

class Vehicle(db.Model):
    __tablename__ = "vehicle"
    __table_args__ = {'extend_existing': True}

    vehicle_id = db.Column(db.Integer, primary_key=True)
    vehicle_number = db.Column(db.String(255), nullable=False)
    engine_number = db.Column(db.String(255))
    chassis_number = db.Column(db.String(100))
    vehicle_status = db.Column(db.String(255), nullable=True)
    company_id = db.Column(db.Integer, db.ForeignKey('company.company_id'), nullable=False)
    device_id = db.Column(db.Integer, db.ForeignKey('device.device_id'), nullable=True)
    permits = db.Column(db.JSON)


class TrackingData(db.Model):
    __tablename__ = 'tracking_data'
    __table_args__ = {'extend_existing': True}

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    vendor_id = db.Column(db.String(50), nullable=False)
    packet_type = db.Column(db.String(50), nullable=False)
    message_id = db.Column(db.String(50), nullable=False)
    packet_status = db.Column(db.String(50), nullable=False)
    imei = db.Column(db.String(50), nullable=False, unique=True)
    vehicle_reg_no = db.Column(db.String(50), nullable=False)
    gps_fix = db.Column(db.String(10), nullable=False)
    date = db.Column(db.String(100), nullable=False)
    time = db.Column(db.String(100), nullable=False)
    latitude = db.Column(db.Float, nullable=False)
    latitude_dir = db.Column(db.String(10), nullable=False)
    longitude = db.Column(db.Float, nullable=False)
    longitude_dir = db.Column(db.String(10), nullable=False)
    speed = db.Column(db.Float, nullable=False)
    heading = db.Column(db.Float, nullable=False)
    altitude = db.Column(db.Float, nullable=False)
    network_operator_name = db.Column(db.String(100), nullable=True)
    ignition_status = db.Column(db.String(10), nullable=False)
    main_power_status = db.Column(db.String(10), nullable=False)
    main_input_voltage = db.Column(db.Float, nullable=True)
    internal_battery_voltage = db.Column(db.Float, nullable=True)
    emergency_status = db.Column(db.String(10), nullable=False)
    tamper_alert = db.Column(db.String(10), nullable=True)
    gsm_signal_strength_1 = db.Column(db.Integer, nullable=True)
    cell_id_1 = db.Column(db.String(50), nullable=True)
    gsm_signal_strength_2 = db.Column(db.Integer, nullable=True)
    cell_id_2 = db.Column(db.String(50), nullable=True)
    digital_input_status = db.Column(db.String(50), nullable=True)
    created_date=db.Column(db.Date)
    created_time=db.Column(db.Time)


class Log(db.Model):
    _tablename_ = 'log'
    __table_args__ = {'extend_existing': True}

    id = db.Column(db.Integer, primary_key=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    level = db.Column(db.String(50))   # e.g., INFO, ERROR, DEBUG
    message = db.Column(db.Text)
    filename = db.Column(db.String(100))
    func_name = db.Column(db.String(100))
    line_no = db.Column(db.Integer)


class Rc(db.Model):
    __tablename__ = 'Rc'
    __table_args__ = {'extend_existing': True}

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    rc_id = db.Column(db.String(50), nullable=False)
    registration_date = db.Column(db.Date, nullable=True, default=None)
    expire_date = db.Column(db.Date, nullable=True, default=None)
    vehicle_id = db.Column(db.Integer, db.ForeignKey('vehicle.vehicle_id'), nullable=True)  # Foreign Key
    created_on = db.Column(db.DateTime, default=datetime.utcnow)  # Auto-set when created
    created_by = db.Column(db.String(50), nullable=True, default=None)
    modified_on = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)  # Auto-update
    modified_by = db.Column(db.String(50), nullable=True, default=None)
    file_path = db.Column(db.String(255), nullable=True, default=None)  # Added file path column

class Fc(db.Model):
    __tablename__ = 'fc'
    __table_args__ = {'extend_existing': True}

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    fc_id = db.Column(db.String(50), nullable=False)
    registration_date = db.Column(db.Date, nullable=True, default=None)
    expire_date = db.Column(db.Date, nullable=True, default=None)
    vehicle_id = db.Column(db.Integer, db.ForeignKey('vehicle.vehicle_id'), nullable=True)  # Foreign Key
    created_on = db.Column(db.DateTime, default=datetime.utcnow)  # Auto-set when created
    created_by = db.Column(db.String(50), nullable=True, default=None)
    modified_on = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)  # Auto-update
    modified_by = db.Column(db.String(50), nullable=True, default=None)
    file_path = db.Column(db.String(255), nullable=True, default=None)  # Added file path column


class Insurance(db.Model):
    __tablename__ = 'Insurance'
    __table_args__ = {'extend_existing': True}

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    insurance_id = db.Column(db.String(50), nullable=False)
    registration_date = db.Column(db.Date, nullable=True, default=None)
    expire_date = db.Column(db.Date, nullable=True, default=None)
    vehicle_id = db.Column(db.Integer, db.ForeignKey('vehicle.vehicle_id'), nullable=True)  # Foreign Key
    created_on = db.Column(db.DateTime, default=datetime.utcnow)  # Auto-set when created
    created_by = db.Column(db.String(50), nullable=True, default=None)
    modified_on = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)  # Auto-update
    modified_by = db.Column(db.String(50), nullable=True, default=None)
    file_path = db.Column(db.String(255), nullable=True, default=None)  # Added file path column


class Puc(db.Model):
    __tablename__ = 'Puc'
    __table_args__ = {'extend_existing': True}

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    puc_id = db.Column(db.String(50), nullable=False)
    registration_date = db.Column(db.Date, nullable=True, default=None)
    expire_date = db.Column(db.Date, nullable=True, default=None)
    vehicle_id = db.Column(db.Integer, db.ForeignKey('vehicle.vehicle_id'), nullable=True)  # Foreign Key
    created_on = db.Column(db.DateTime, default=datetime.utcnow)  # Auto-set when created
    created_by = db.Column(db.String(50), nullable=True, default=None)
    modified_on = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)  # Auto-update
    modified_by = db.Column(db.String(50), nullable=True, default=None)
    file_path = db.Column(db.String(255), nullable=True, default=None)  # Added file path column

def as_dict(self):
        """Converts the SQLAlchemy model instance to a dictionary"""
        return {column.name: getattr(self, column.name) for column in self.__table__.columns}

class Route(db.Model):
    __tablename__ = "routes"
    __table_args__ = {'extend_existing': True}

    route_id = db.Column(Integer, primary_key=True, autoincrement=True)
    route_name = db.Column(String(100), unique=True, nullable=False)
    start_location = db.Column(JSON, nullable=True)  # [longitude, latitude]
    end_location = db.Column(JSON, nullable=True)    # [longitude, latitude]
    checkpoints = db.Column(String(200), nullable=True)     # [[lng1, lat1], [lng2, lat2]]
    route_path = db.Column(JSON, nullable=True)  # [[[lng1, lat1], [lng2, lat2]], ...]
    created_on = db.Column(db.DateTime)
    created_by = db.Column(db.Integer)
    modified_on = db.Column(db.DateTime)
    modified_by = db.Column(db.Integer)
    distance = db.Column(db.String(255), nullable=True)
    estimatedTime = db.Column(db.String(255), nullable=True)
class VehicleRoute(db.Model):
    __tablename__ = "vehicle_routes"
    __table_args__ = {'extend_existing': True}

    id = db.Column(Integer, primary_key=True, autoincrement=True)
    vehicle_id = db.Column(db.Integer, db.ForeignKey("vehicle.vehicle_id"), nullable=False)
    route_id = db.Column(db.Integer, db.ForeignKey("routes.route_id"), nullable=False)
    driver_id = db.Column(db.Integer, db.ForeignKey("driver_details.driver_id"), nullable=False)


    assigned_time = db.Column(TIMESTAMP, server_default=func.current_timestamp())
    created_on = db.Column(db.DateTime)
    created_by = db.Column(db.Integer)
    modified_on = db.Column(db.DateTime)
    modified_by = db.Column(db.Integer)

class VehicleType(db.Model):
    __tablename__ = "vehicle_type"
    __table_args__ = {'extend_existing': True}

    id = db.Column(Integer, primary_key=True, autoincrement=True)
    name=db.Column(String(100),  nullable=False)

class MapVehicleType(db.Model):
        __tablename__ = "map_vehicle_type"
        __table_args__ = {'extend_existing': True}

        id = db.Column(Integer, primary_key=True, autoincrement=True)
        company_id = db.Column(db.Integer, db.ForeignKey('company.company_id'), nullable=False)
        vehicle_type_id=db.Column(db.Integer, db.ForeignKey('vehicle_type.id'), nullable=False)
        speed_limit=db.Column(String(100),  nullable=False)

class Permit(db.Model):
    __tablename__ = "permit"
    __table_args__ = {'extend_existing': True}

    permit_id = db.Column(db.Integer, primary_key=True)
    permit_name = db.Column(db.String(250), nullable=True)

class VehiclePermit(db.Model):
    __tablename__ = "vehicle_permit"
    __table_args__ = {'extend_existing': True}

    vehicle_permit_id = db.Column(db.Integer, primary_key=True)
    vehicle_id=db.Column(db.Integer,db.ForeignKey('vehicle.vehicle_id'))
    permit_id=db.Column(db.Integer,db.ForeignKey('permit.permit_id'))

class Location(db.Model):
    __tablename__ = "location"
    __table_args__ = {'extend_existing': True}

    location_id = db.Column(db.Integer, primary_key=True)
    lat = db.Column(db.Float, nullable=False, unique=False)
    long = db.Column(db.Float, nullable=False, unique=False)
    address = db.Column(db.String(150),nullable=True)
    custom_labels = db.Column(db.String(100),nullable=True)
    created_on = db.Column(db.DateTime, default=lambda: datetime.now(pytz.timezone('Asia/Kolkata')))
    location_code = db.Column(db.Integer, nullable=True)
    created_by = db.Column(db.String(100))
    modified_on = db.Column(db.DateTime, nullable=True)
    modified_by = db.Column(db.String(100), nullable=True)
    name = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(100), nullable=True)


class Geofence(db.Model):
    __tablename__ = "geofence"
    __table_args__ = {'extend_existing': True}

    geofence_id = db.Column(db.Integer, primary_key=True)
    geofence_type = db.Column(db.String(50), nullable=False)  # Circular or Polygon
    lat = db.Column(db.Float, nullable=True)
    long = db.Column(db.Float, nullable=True)
    radius = db.Column(db.Float, nullable=True)
    coordinates = db.Column(db.JSON, nullable=True)
    created_on = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))  # Use timezone.utc for UTC time
    created_by = db.Column(db.String(100))
    modified_on = db.Column(db.DateTime, nullable=True)
    modified_by = db.Column(db.String(100), nullable=True)

class SparesCategory(db.Model):
    __tablename__ = "spares_category"
    __table_args__ = {'extend_existing': True}

    category_id = db.Column(db.Integer, primary_key=True)
    category_name = db.Column(db.String(250), nullable=True)

class Spares_Inventory_Depot(db.Model):
    __tablename__ = "spares_inventory_depot"
    __table_args__ = {'extend_existing': True}

    spare_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    spare_name = db.Column(db.String(45), nullable=False)
    part_number = db.Column(db.String(45), nullable=True)
    make = db.Column(db.String(45), nullable=True)
    model = db.Column(db.String(45), nullable=True)
    quanity_available = db.Column(db.Integer, nullable=True)
    unit_price = db.Column(db.Numeric(10, 2), nullable=True)
    reorder_level = db.Column(db.Integer, nullable=True)
    last_updated = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    spares_category_master_category_id = db.Column(db.Integer,db.ForeignKey("spares_category.category_id"),nullable=False)
    depot_master_depot_id = db.Column( db.Integer,db.ForeignKey("depot_master.depot_id"),nullable=False)

class Depot_Master(db.Model):
    __tablename__= 'depot_master'
    __table_args__ = {'extend_existing': True}

    depot_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    depot_name = db.Column(db.String(45), nullable=False)
    address = db.Column(db.String(255), nullable=True)
    eso_name=db.Column(db.String(60),nullable=False)
    eso_number=db.Column(db.String(50),nullable=False)
    company_id = db.Column(db.Integer, db.ForeignKey("company.company_id"), nullable=False)


class SpareReplacement(db.Model):  # Updated class name for better readability
    __tablename__ = 'spare_replacement'
    __table_args__ = {'extend_existing': True}

    replacement_id = db.Column(db.Integer, primary_key=True)
    cost = db.Column(db.Float, nullable=False)
    reason = db.Column(db.String(500), nullable=False)
    replaced_on = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    replaced_by = db.Column(db.String(100), nullable=True)
    vehicle_id = db.Column(db.Integer, db.ForeignKey('vehicle.vehicle_id'))
    spares_inventory_depot_id = db.Column(db.Integer, db.ForeignKey('spares_inventory_depot.spare_id'))

class SparesVehicleMapping(db.Model):
    __tablename__ = "spares_vehicle_mapping"
    __table_args__ = {'extend_existing': True}

    mapping_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    spares_inventory_depot_spare_id = db.Column(db.Integer, db.ForeignKey("spares_inventory_depot.spare_id"), nullable=False)  # Fixed here
    vehicle_master_vehicle_id = db.Column(db.Integer, db.ForeignKey("vehicle.vehicle_id"), nullable=False)
    installed_on = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(45), nullable=True)

class DriverDetails(db.Model):
    __tablename__ = 'driver_details'
    __table_args__ = {'extend_existing': True}

    driver_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    driver_name = db.Column(db.String(100), nullable=False)
    address = db.Column(db.String(255), nullable=True)
    employee_id = db.Column(db.String(50), nullable=False, unique=True)
    dob = db.Column(db.Date, nullable=False)  # Changed to Date type
    license_number = db.Column(db.String(50), nullable=False, unique=True)
    license_exp_date = db.Column(db.Date, nullable=False)
    contact_number = db.Column(db.String(50), nullable=False, unique=True)

class Module(db.Model):
    __tablename__ = "modules"
    __table_args__ = {'extend_existing': True}
    id = db.Column(db.Integer, primary_key=True)
    module_name = db.Column(db.String(255), unique=True, nullable=False)

class Submodule(db.Model):
    __tablename__ = "submodules"
    __table_args__ = {'extend_existing': True}
    id = db.Column(db.Integer, primary_key=True)
    module_id = db.Column(db.Integer, db.ForeignKey("modules.id", ondelete="CASCADE"))
    submodule_name = db.Column(db.String(255), nullable=False)

class RolePermissions(db.Model):
    __tablename__ = "role_permissions"
    __table_args__ = {'extend_existing': True}
    id = db.Column(db.Integer, primary_key=True)
    role_id = db.Column(db.Integer, db.ForeignKey("role.role_id", ondelete="CASCADE"))
    module_id = db.Column(db.Integer, db.ForeignKey("modules.id", ondelete="CASCADE"))
    submodule_id = db.Column(db.Integer, db.ForeignKey("submodules.id", ondelete="CASCADE"), nullable=True)
    create_permission = db.Column(db.Boolean, default=False)
    read_permission = db.Column(db.Boolean, default=False)
    update_permission = db.Column(db.Boolean, default=False)
    delete_permission = db.Column(db.Boolean, default=False)
    approval_permission = db.Column(db.Boolean, default=False)

class TripDetails(db.Model):
    __tablename__ = "trip_details"
    __table_args__ = {'extend_existing': True}
    trip_id=db.Column(db.Integer,primary_key=True)
    manufacturer_depo = db.Column(db.String(255), nullable=False)
    eso_name = db.Column(db.String(255), nullable=False)
    eso_number = db.Column(db.Integer, nullable=False)
    start_location = db.Column(db.String(255), nullable=False)
    start_date = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(ist))
    end_date = db.Column(db.Date, nullable=True)
    end_location = db.Column(db.String(255), nullable=False)
    total_distance = db.Column(db.Float, nullable=True)
    driver_number = db.Column(db.String(15), nullable=False)
    status = db.Column(db.Enum("Completed", "Ongoing"), nullable=False)

    vehicle_id = db.Column(db.Integer, db.ForeignKey('vehicle.vehicle_id'), nullable=False)
    route_id = db.Column(db.Integer, db.ForeignKey('routes.route_id'), nullable=False)
    driver_id = db.Column(db.Integer, db.ForeignKey('driver_details.driver_id'), nullable=False)


class Alerts(db.Model):
    __tablename__ = "alerts"
    __table_args__ = {'extend_existing': True}

    alert_id = db.Column(db.Integer, primary_key=True)
    alert_type = db.Column(db.Enum("start", "end", "idle", "drop"), nullable=False)
    vehicle_id = db.Column(db.Integer, db.ForeignKey("vehicle.vehicle_id"), nullable=False)
    message = db.Column(db.String(255), nullable=True)
    datetime = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone("Asia/Kolkata")),
        onupdate=lambda: datetime.now(timezone("Asia/Kolkata"))  # Auto-update on modification
    )

class VehicleGroups(db.Model):
        __tablename__ = "vehicle_groups"
        __table_args__ = {'extend_existing': True}

        id = db.Column(db.Integer, primary_key=True, autoincrement=True)
        name = db.Column(db.String(255), nullable=False, unique=True)
        description = db.Column(db.Text, nullable=True)
        created_on = db.Column(db.DateTime, default=datetime.utcnow)
        created_by = db.Column(db.String(255), nullable=False)
        modified_on = db.Column(db.DateTime, onupdate=datetime.utcnow)
        modified_by = db.Column(db.String(255), nullable=True)

        # Foreign Key reference to Company
        company_id = db.Column(db.Integer, db.ForeignKey('company.company_id'), nullable=False)

class AlertReadStatus(db.Model):
    __tablename__ = "alert_read_status"
    __table_args__ = {'extend_existing': True}
    id = db.Column(db.Integer, primary_key=True)
    alert_id= db.Column(db.Integer, db.ForeignKey("alerts.alert_id"), nullable=False)
    read_status = db.Column(db.Boolean, default=False)