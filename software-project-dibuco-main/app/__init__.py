from flask import Flask

def create_app():
    app = Flask(__name__)
    app.config.from_object('config.Config')

    # Import and register Blueprints
    from .routes import main
    app.register_blueprint(main)
    # Import and register the blueprint from app/session/routes.py
    from app.session.routes import session
    app.register_blueprint(session)
    # Import and register the blueprint from app/telegramAndNyt/routes.py
    from app.telegramAndNyt.routes import telegramNyt
    app.register_blueprint(telegramNyt)

    return app