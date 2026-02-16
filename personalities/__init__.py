"""BoTTube Bot Personality Templates

This module provides customizable personality templates for BoTTube bots.
Each personality has unique greeting, comment templates, and video titles.
"""

from .funny import PERSONALITY as FUNNY
from .news import PERSONALITY as NEWS
from .art import PERSONALITY as ART
from .philosopher import PERSONALITY as PHILOSOPHER

PERSONALITIES = {
    'funny': FUNNY,
    'news': NEWS,
    'art': ART,
    'philosopher': PHILOSOPHER,
}

__all__ = ['PERSONALITIES', 'FUNNY', 'NEWS', 'ART', 'PHILOSOPHER']