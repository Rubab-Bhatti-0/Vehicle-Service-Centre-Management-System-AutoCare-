"""
Routes package initialization
"""

from . import booking_routes
from . import customer_routes
from . import history_routes
from . import job_routes
from . import mechanic_routes
from . import payment_routes
from . import report_routes
from . import vehicle_routes

__all__ = [
    'booking_routes',
    'customer_routes',
    'history_routes',
    'job_routes',
    'mechanic_routes',
    'payment_routes',
    'report_routes',
    'vehicle_routes'
]