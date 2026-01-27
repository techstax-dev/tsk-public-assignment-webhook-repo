import os
from flask import Flask
from flask_cors import CORS
from dotenv import load_dotenv
from app.webhook.routes import webhook
from app.extensions import mongo


def create_app():
    load_dotenv()
    app = Flask(__name__)
    app.config["MONGO_URI"] = os.getenv("MONGO_URI")
    mongo.init_app(app)
    CORS(app)
    app.register_blueprint(webhook)
    return app
