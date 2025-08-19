from .routes import session

def init_app(app):
    app.register_blueprint(session)