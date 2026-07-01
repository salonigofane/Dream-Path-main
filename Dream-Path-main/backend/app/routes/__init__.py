from app.routes.analysis_routes import analysis_bp
from app.routes.auth_routes import auth_bp
from app.routes.interview_routes import interview_bp
from app.routes.profile_routes import profile_bp
from app.routes.recommend_routes import recommend_bp
from app.routes.resume_routes import resume_bp
from app.routes.roadmap_routes import roadmap_bp

ALL_BLUEPRINTS = [
    auth_bp,
    profile_bp,
    analysis_bp,
    roadmap_bp,
    recommend_bp,
    resume_bp,
    interview_bp,
]
