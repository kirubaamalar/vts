from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from config import config
from services.models.models import Role,User,Permission,Role_Permission,Company,Device,Vehicle
from datetime import datetime ,timedelta
# Create SQLAlchemy engine
engine = create_engine(config.Config.SQLALCHEMY_DATABASE_URI)

# Create a session maker
Session = sessionmaker(bind=engine)

# Create a declarative base
Base = declarative_base()

# Create tables in the database
Base.metadata.create_all(engine)

# Create a session
session = Session()

role_data=[
    {'role_name':'admin'},
    {'role_name':'user'}
]

permission_data=[
    {'permission_name':'dashboard',
     'permission_type':'RW'}
]

RP_data=[
    {'role_id':'1',
     'permission_id':'1'}
]

company_data=[
    {
        'company_name':'vivid',
        'company_address':'MRC nagar',
        'contact_name':'adam',
        'contact_number':'9876543210',
        'created_on':datetime.now()
    }
]

user_data=[
    {
        'username':'admin',
        'password':'admin',
        'company_id':'1',
        'role_id':'1'
    }
]

device_data=[

    {'imei_number' : '358250330004309',
    'iccid_number' :'3582503',
    'sim1':'sim1',
    'sim2':'sim2'
    }
]

vehicle_date=[
    {

'vehicle_number' :'KA1234',
'engine_number' :'12345',
'chassis_number' :'123456',
'company_id' :1,
'device_id' :1
    }
]


if not Company.query.first():
    for data in company_data:
        entry = Company(**data)
        session.add(entry)
        session.commit()
else:
    pass

if not Role.query.first():
    for data in role_data:
        entry = Role(**data)
        session.add(entry)
        session.commit()
else:
    pass

if not Permission.query.first():
    for data in permission_data:
        entry = Permission(**data)
        session.add(entry)
        session.commit()
else:
    pass

if not Role_Permission.query.first():
    for data in RP_data:
        entry = Role_Permission(**data)
        session.add(entry)
        session.commit()
else:
    pass

if not Device.query.first():
    for data in user_data:
        entry = Device(**data)
        session.add(entry)
        session.commit()
else:
    pass

if not Vehicle.query.first():
    for data in user_data:
        entry = Vehicle(**data)
        session.add(entry)
        session.commit()
else:
    pass

session.close()