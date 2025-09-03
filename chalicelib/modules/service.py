import os
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.language_models import BaseChatModel
from ..helpers.llm_loader import get_available_llm
from ..constants.recommendation import RecommendationConstants
from dotenv import load_dotenv
import json
from datetime import datetime

load_dotenv()

class RecommendationService:
    def __init__(self):
        self.model = get_available_llm()
        
        # Prompt fixe pour la recommandation
        self.recommendation_prompt = ChatPromptTemplate.from_messages([
            ("system", """Tu es un expert en recrutement et en évaluation de candidats. 
            
Ton rôle est d'analyser les rapports fournis et de générer des recommandations précises et actionnables.

INSTRUCTIONS :
1. Analyse le rapport CV et le rapport d'entretien fournis
2. Identifie les points forts et les axes d'amélioration du candidat
3. Évalue l'adéquation avec le poste visé
4. Génère des recommandations spécifiques

FORMAT DE RÉPONSE OBLIGATOIRE (JSON) :
{{
  "score_global": "note sur 10",
  "adequation_poste": "Excellent/Bon/Moyen/Faible",
  "points_forts": ["point 1", "point 2", "point 3"],
  "axes_amelioration": ["axe 1", "axe 2", "axe 3"],
  "recommandations": {{
    "decision": "Recommandé/À revoir/Non recommandé",
    "justification": "justification détaillée",
    "prochaines_etapes": ["étape 1", "étape 2"]
  }},
  "commentaires_specifiques": {{
    "competences_techniques": "analyse des hard skills",
    "competences_comportementales": "analyse des soft skills",
    "experience": "analyse de l'expérience",
    "motivation": "analyse de la motivation"
  }}
}}

Sois précis, objectif et constructif dans tes recommandations."""),
            ("human", """RAPPORT CV :
{cv_report}

RAPPORT ENTRETIEN :
{interview_report}

POSTE VISÉ : {job_title}

Analyse ces informations et génère tes recommandations.""")
        ])

    def generate_recommendation(self, cv_report: str, interview_report: str, job_title: str) -> dict:
        """
        Génère une recommandation basée sur les rapports CV et entretien
        
        Args:
            cv_report (str): Rapport généré à partir du CV
            interview_report (str): Rapport généré suite à l'entretien
            job_title (str): Titre du poste visé
            
        Returns:
            dict: Recommandations structurées
        """
        try:
            chain = self.recommendation_prompt | self.model | StrOutputParser()
            
            response = chain.invoke({
                "cv_report": cv_report,
                "interview_report": interview_report,
                "job_title": job_title
            })
            
            # Parse la réponse JSON
            recommendation_data = json.loads(response)
            
            # Ajoute des métadonnées
            recommendation_data["metadata"] = {
                "generated_at": datetime.utcnow().isoformat(),
                "job_title": job_title,
                "service_version": "1.0.0"
            }
            
            return recommendation_data
            
        except json.JSONDecodeError as e:
            print(f"Erreur de parsing JSON : {str(e)}")
            return self._generate_fallback_recommendation(cv_report, interview_report, job_title)
            
    @staticmethod
    def test_with_static_data():
        """
        Méthode de test qui utilise des données statiques pour tester le service de recommandation
        
        Returns:
            dict: Résultat de la recommandation
        """
        # Exemple de rapport CV
        cv_report = """
        ANALYSE DU CV:
        - Formation: Master en Informatique, Université de Paris
        - Expérience: 5 ans en développement full-stack
        - Technologies maîtrisées: Python, JavaScript, React, Node.js, ML/AI
        - Certifications: AWS Certified Developer
        - Langues: Français (natif), Anglais (professionnel)
        
        POINTS FORTS:
        - Solide formation académique
        - Expérience fullstack pertinente
        - Certifications cloud
        - Compétences en AI/ML
        
        POINTS D'ATTENTION:
        - Pas d'expérience directe dans une équipe AI
        - Besoin de renforcer les connaissances en ML production
        """

        # Exemple de rapport d'entretien
        interview_report = """
        COMPTE-RENDU D'ENTRETIEN:
        
        TECHNIQUE:
        - Excellente maîtrise des concepts de programmation
        - Bonne compréhension des principes d'AI/ML
        - A réussi les tests techniques avec succès
        
        SOFT SKILLS:
        - Communication: Excellente capacité à expliquer des concepts techniques
        - Travail d'équipe: Bonne expérience en collaboration
        - Leadership: A mené des projets techniques
        
        MOTIVATION:
        - Très intéressé par notre projet d'IA
        - Souhaite évoluer vers un rôle plus centré sur l'IA
        - Montre un réel enthousiasme pour apprendre
        
        CULTURE:
        - Bonne adéquation avec nos valeurs
        - Approche orientée apprentissage continu
        - Attitude positive et constructive
        
        POINTS D'ATTENTION:
        - Préfère le travail en autonomie
        - Besoin de montée en compétences sur certains aspects ML
        """

        # Poste visé
        job_title = "Senior Software Engineer - AI Team"

        try:
            # Création d'une instance du service
            service = RecommendationService()
            
            # Génération de la recommandation
            return service.generate_recommendation(cv_report, interview_report, job_title)
            
        except Exception as e:
            print(f"Erreur lors de la génération de recommandation : {str(e)}")
            return None

    def _generate_fallback_recommendation(self, cv_report: str, interview_report: str, job_title: str) -> dict:
        """Génère une recommandation de fallback en cas d'erreur"""
        return {
            "score_global": "N/A",
            "adequation_poste": "À analyser manuellement",
            "points_forts": ["Analyse automatique non disponible"],
            "axes_amelioration": ["Révision manuelle requise"],
            "recommandations": {
                "decision": "À revoir",
                "justification": "Erreur lors de l'analyse automatique - révision manuelle nécessaire",
                "prochaines_etapes": ["Analyse manuelle du candidat"]
            },
            "commentaires_specifiques": {
                "competences_techniques": "Analyse non disponible",
                "competences_comportementales": "Analyse non disponible", 
                "experience": "Analyse non disponible",
                "motivation": "Analyse non disponible"
            },
            "metadata": {
                "generated_at": datetime.utcnow().isoformat(),
                "job_title": job_title,
                "service_version": "1.0.0",
                "status": "fallback"
            }
        }

    def test_with_static_data(self):
        """Teste le service avec des données statiques"""
        
        # Données de test statiques
        cv_report_example = """
RAPPORT D'ANALYSE CV - Jean Dupont

INFORMATIONS GÉNÉRALES :
- Nom : Jean Dupont
- Expérience totale : 5 ans
- Secteur : Développement web

COMPÉTENCES TECHNIQUES :
- Python : Niveau avancé (3 ans d'expérience)
- JavaScript/React : Niveau intermédiaire (2 ans)
- Bases de données : MySQL, MongoDB
- Cloud : AWS (certification en cours)

EXPÉRIENCE PROFESSIONNELLE :
- 2022-2024 : Développeur Full Stack chez TechCorp (2 ans)
- 2020-2022 : Développeur Junior chez StartupXYZ (2 ans)
- 2019-2020 : Stage développement chez WebAgency (1 an)

FORMATION :
- Master Informatique - Université Paris (2019)
- Formation continue AWS Cloud Practitioner (en cours)

POINTS FORTS DÉTECTÉS :
- Progression continue des responsabilités
- Compétences techniques solides en Python
- Expérience variée (startup + grande entreprise)
- Formation continue active

POINTS D'ATTENTION :
- Expérience limitée en management d'équipe
- Manque d'expérience en méthodologies Agile/Scrum
"""

        interview_report_example = """
RAPPORT D'ENTRETIEN - Jean Dupont

DATE : 15 Janvier 2025
DURÉE : 45 minutes
TYPE : Entretien mixte (chat + audio)

ÉVALUATION PAR CATÉGORIE :

MISSION ET MOTIVATION (Score: 8/10) :
- Très motivé par le poste de Lead Developer
- Bonne compréhension des enjeux techniques de l'entreprise
- Projet de carrière clair vers le management technique

COMPÉTENCES TECHNIQUES (Score: 7/10) :
- Excellente maîtrise de Python et des frameworks modernes
- Bonne connaissance de l'architecture microservices
- Quelques lacunes sur Kubernetes mais montre une volonté d'apprendre
- Expérience solide avec les bases de données NoSQL

COMPÉTENCES COMPORTEMENTALES (Score: 9/10) :
- Communication claire et structurée
- Capacité d'adaptation démontrée par les exemples donnés
- Leadership naturel observé lors de la description de projets
- Très bon esprit d'équipe

COMPÉTENCES LINGUISTIQUES (Score: 8/10) :
- Français natif - expression orale excellente
- Anglais technique solide pour la documentation
- Capacité à expliquer des concepts complexes clairement

SYNTHÈSE GÉNÉRALE :
Candidat prometteur avec un profil technique solide et d'excellentes soft skills. 
Montre une réelle motivation pour évoluer vers des responsabilités de leadership.
Quelques points techniques à renforcer mais rien de bloquant.

OBSERVATIONS PARTICULIÈRES :
- Très à l'aise pendant l'entretien
- Questions pertinentes sur l'équipe et les projets
- Approche pragmatique des problèmes techniques
"""

        job_title_example = "Lead Developer Python"
        
        print("=== TEST DU SERVICE DE RECOMMANDATION ===\n")
        print(f"Poste visé : {job_title_example}")
        print(f"Génération de la recommandation...\n")
        
        # Génération de la recommandation
        recommendation = self.generate_recommendation(
            cv_report=cv_report_example,
            interview_report=interview_report_example,
            job_title=job_title_example
        )
        
        if recommendation:
            print("✅ RECOMMANDATION GÉNÉRÉE AVEC SUCCÈS !")
            print(json.dumps(recommendation, indent=2, ensure_ascii=False))
        else:
            print("❌ Erreur lors de la génération de la recommandation")
            
        return recommendation

# Exemple d'utilisation
if __name__ == "__main__":
    # Initialisation du service
    recommendation_service = RecommendationService()
    
    # Test avec des données statiques
    result = recommendation_service.test_with_static_data()