from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_restful import Api

db = SQLAlchemy()
login_manager = LoginManager()
api = Api()

def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = 'your-secret-key'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///store.db'

    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'login'
    api.init_app(app)

    # from . import routes, api as api_module
    # app.register_blueprint(routes.main)
    # api_module.register_resources(api)


    # return app


    from .routes import routes_bp
    app.register_blueprint(routes_bp)

    return app
