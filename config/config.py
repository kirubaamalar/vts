from datetime import timedelta
class Config():
    SQLALCHEMY_POOL_SIZE = 10
    SQLALCHEMY_MAX_OVERFLOW = 20
    SQLALCHEMY_DATABASE_URI = "mysql+pymysql://root:root@127.0.0.1:3306/vtstasmacdemo"
    SQLALCHEMY_TRACK_MODIFICATIONS = True
    SWAGGER_LOC="D:/Flask/vts-python/swagger"
    API_URL = "/vts"
    JWT_ACCESS_TOKEN_EXPIRES=timedelta(days=1)


