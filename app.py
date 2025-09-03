from chalice import Chalice
from chalicelib.modules.controller import recommendation_blueprint

app = Chalice(app_name='recommendation')
app.register_blueprint(recommendation_blueprint)

@app.route('/')
def index():
    return {
        'service': 'AI Recommendation Service',
        'status': 'running',
        'endpoints': [
            '/test-recommendation - GET - Test avec données statiques',
            '/recommendation - POST - Génération de recommandation'
        ]
    }

