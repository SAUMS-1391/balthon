"""
Bauson — Python library for sync and async Bale bots

|||||  |||||| ||  ||  ||||| |||||| ||  ||
||  || ||  || ||  || ||     ||  || ||| ||
|||||  |||||| ||  ||  ||||  ||  || ||||||
||  || ||  || ||  ||     || ||  || || |||
|||||  ||  || |||||| |||||  |||||| ||  ||


Documents: https://bauson.readthedocs.io

Official Channel: https://ble.ir/saums_channel
Github: https://Github.com/saums-1391/bauson
Pypi: https://pypi.org/project/bauson
Payagit: https://payagit.pn-src.ir/saums-1391/bauson
"""

from .bot import BotClient
from .filters import filters

__all__ = ["BotClient", "filters"]

__version__ = '1.10.1'
