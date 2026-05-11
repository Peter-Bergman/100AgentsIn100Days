from dataclasses import dataclass
from typing import Callable

@dataclass
class UserIntent():
    short_label: str
    description: str
    action: Callable
    requires_confirmation: bool = False

@dataclass
class Customer():
    customer_id: str
    name: str
    phone_number: str
