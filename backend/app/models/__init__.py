# Models package — import all models here so SQLAlchemy registers them with Base.metadata
from app.core.database import Base  # noqa: F401
from app.models.hardware import HardwareScan  # noqa: F401
from app.models.ai_model import AIModel  # noqa: F401
from app.models.session import Session, Message  # noqa: F401
from app.models.intelligence import TaskOutcome, ExpertMetric  # noqa: F401
