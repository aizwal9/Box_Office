from threading import Lock
from typing import Dict
import uuid

events : Dict[uuid.UUID,dict] = {}
holds : Dict[uuid.UUID,dict] = {}
bookings : Dict[uuid.UUID,dict] = {}

event_locks : Dict[uuid.UUID,Lock] = {}