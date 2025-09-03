from chalice import Blueprint
from ..constants.recommendation import RecommendationConstants
from .service import RecommendationService

# Création du blueprint pour les routes de recommandation
recommendation_blueprint = Blueprint(__name__)
service = RecommendationService()

@recommendation_blueprint.route('/test-recommendation', methods=['GET'])
def test_recommendation():
    """
    Endpoint de test qui génère une recommandation avec des données statiques
    """
    try:
        recommendation = service.test_with_static_data()
        return {
            "success": True,
            "data": recommendation
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }

@recommendation_blueprint.route('/recommendation', methods=['POST'])
def generate_recommendation():
    """
    Endpoint pour générer une recommandation basée sur les rapports fournis
    """
    try:
        # Récupération des données du corps de la requête
        request = recommendation_blueprint.current_request
        body = request.json_body
        
        # Validation des données requises
        cv_report = body.get('cv_report')
        interview_report = body.get('interview_report')
        job_title = body.get('job_title')
        
        if not cv_report:
            return {"success": False, "error": "cv_report est requis"}

        if not interview_report:
            return {"success": False, "error": "interview_report est requis"}
        if not job_title:
            return {"success": False, "error": "job_title est requis"}
            
        # Génération de la recommandation
        recommendation = service.generate_recommendation(
            cv_report=cv_report,
            interview_report=interview_report,
            job_title=job_title
        )
        
        return {
            "success": True,
            "data": recommendation
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }

