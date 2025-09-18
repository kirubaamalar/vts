import logging
from flask import Flask
from services import db
from models.models import Log

class DatabaseHandler(logging.Handler):
    """ Custom logging handler that stores logs in the database. """

    def emit(self, record):
        log_entry = Log(
            level=record.levelname,
            message=record.getMessage(),
            filename=record.filename,
            func_name=record.funcName,
            line_no=record.lineno
        )
        db.session.add(log_entry)
        db.session.commit()

# Initialize the logging system
def setup_db_logger(app):

    #db.init_app(app)
    handler = DatabaseHandler()
    handler.setLevel(logging.INFO)

    # Attach the handler to the logger
    app.logger.addHandler(handler)
    app.logger.setLevel(logging.INFO)


    return app.logger

