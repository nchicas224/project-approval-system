import json

from django.conf import settings
from django.utils import timezone


ANALYTICS_FILE = settings.BASE_DIR / 'analytics.txt'


def log_event(event_name, actor=None, **metadata):
    """Append a lightweight analytics event to analytics.txt."""
    actor_id = actor.pk if actor and getattr(actor, 'pk', None) else None
    actor_username = actor.username if actor and getattr(actor, 'username', None) else None

    event = {
        'timestamp': timezone.now().isoformat(),
        'event': event_name,
        'actor_id': actor_id,
        'actor_username': actor_username,
        'metadata': metadata,
    }

    with ANALYTICS_FILE.open('a', encoding='utf-8') as analytics_file:
        analytics_file.write(json.dumps(event, default=str))
        analytics_file.write('\n')
