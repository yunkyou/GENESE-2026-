# Import every table from one place
from app.models.voter import Voter
from app.models.analyst import Analyst
from app.models.ballot import Ballot, ChainHead
from app.models.audit_log import AuditLog

__all__ = ["Voter", "Analyst", "Ballot", "ChainHead", "AuditLog"]
