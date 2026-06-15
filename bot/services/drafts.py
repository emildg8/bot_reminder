from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import logging
import uuid

from bot.services.chat_ctx import ChatKind
from bot.services.nlp.schemas import ParsedReminder

logger = logging.getLogger(__name__)

DRAFT_TTL = timedelta(hours=1)
EDIT_PENDING_TTL = timedelta(hours=2)
SEARCH_PENDING_TTL = timedelta(minutes=10)


@dataclass
class DraftEntry:
    parsed_items: list[ParsedReminder]
    user_id: int
    created_at: datetime
    mention_telegram_id: int | None = None
    mention_username: str | None = None
    mention_source: str | None = None  # "text" | "reply"
    mention_provided: bool = False
    edit_reminder_id: int | None = None
    collective_chat_id: int | None = None
    collective_chat_kind: ChatKind | None = None
    delivery_chat_id: int | None = None
    group_hint_message_id: int | None = None

    @property
    def parsed(self) -> ParsedReminder:
        return self.parsed_items[0]


_draft_entries: dict[str, DraftEntry] = {}
_edit_pending: dict[int, tuple[int, datetime]] = {}
_search_pending: dict[int, datetime] = {}


def store_draft(
    user_id: int,
    parsed: ParsedReminder | None = None,
    *,
    parsed_items: list[ParsedReminder] | None = None,
    mention_telegram_id: int | None = None,
    mention_username: str | None = None,
    mention_source: str | None = None,
    mention_provided: bool = False,
    edit_reminder_id: int | None = None,
    collective_chat_id: int | None = None,
    collective_chat_kind: ChatKind | None = None,
    delivery_chat_id: int | None = None,
    group_hint_message_id: int | None = None,
) -> str:
    items = parsed_items if parsed_items is not None else ([parsed] if parsed else [])
    if not items:
        raise ValueError("Draft requires at least one parsed reminder")

    prune_expired()
    draft_id = uuid.uuid4().hex[:12]
    _draft_entries[draft_id] = DraftEntry(
        parsed_items=items,
        user_id=user_id,
        created_at=datetime.now(timezone.utc),
        mention_telegram_id=mention_telegram_id,
        mention_username=mention_username,
        mention_source=mention_source,
        mention_provided=mention_provided,
        edit_reminder_id=edit_reminder_id,
        collective_chat_id=collective_chat_id,
        collective_chat_kind=collective_chat_kind,
        delivery_chat_id=delivery_chat_id,
        group_hint_message_id=group_hint_message_id,
    )
    return draft_id


def set_draft_group_hint(draft_id: str, user_id: int, message_id: int) -> None:
    entry = _draft_entries.get(draft_id)
    if entry is None or entry.user_id != user_id:
        return
    entry.group_hint_message_id = message_id


def get_draft(draft_id: str, user_id: int) -> DraftEntry | None:
    entry = _draft_entries.get(draft_id)
    if entry is None or entry.user_id != user_id:
        return None
    if datetime.now(timezone.utc) - entry.created_at > DRAFT_TTL:
        _draft_entries.pop(draft_id, None)
        return None
    return entry


def pop_draft(draft_id: str, user_id: int) -> DraftEntry | None:
    entry = _draft_entries.pop(draft_id, None)
    if entry is None or entry.user_id != user_id:
        return None
    return entry


def discard_draft(draft_id: str, user_id: int | None = None) -> None:
    entry = _draft_entries.get(draft_id)
    if entry is not None and user_id is not None and entry.user_id != user_id:
        return
    _draft_entries.pop(draft_id, None)


def set_edit_pending(user_id: int, reminder_id: int) -> None:
    _edit_pending[user_id] = (reminder_id, datetime.now(timezone.utc))


def pop_edit_pending(user_id: int) -> int | None:
    item = _edit_pending.pop(user_id, None)
    if item is None:
        return None
    reminder_id, created_at = item
    if datetime.now(timezone.utc) - created_at > EDIT_PENDING_TTL:
        return None
    return reminder_id


def clear_edit_pending(user_id: int) -> None:
    _edit_pending.pop(user_id, None)


def set_search_pending(user_id: int) -> None:
    _search_pending[user_id] = datetime.now(timezone.utc)


def pop_search_pending(user_id: int) -> bool:
    created_at = _search_pending.pop(user_id, None)
    if created_at is None:
        return False
    if datetime.now(timezone.utc) - created_at > SEARCH_PENDING_TTL:
        return False
    return True


def clear_search_pending(user_id: int) -> None:
    _search_pending.pop(user_id, None)


def prune_expired() -> int:
    """Удаляет устаревшие черновики и режим редактирования. Возвращает число удалённых."""
    now = datetime.now(timezone.utc)
    removed = 0

    for draft_id, entry in list(_draft_entries.items()):
        if now - entry.created_at > DRAFT_TTL:
            _draft_entries.pop(draft_id, None)
            removed += 1

    for user_id, (_, created_at) in list(_edit_pending.items()):
        if now - created_at > EDIT_PENDING_TTL:
            _edit_pending.pop(user_id, None)
            removed += 1

    for user_id, created_at in list(_search_pending.items()):
        if now - created_at > SEARCH_PENDING_TTL:
            _search_pending.pop(user_id, None)
            removed += 1

    if removed:
        logger.debug("Pruned %s expired draft/edit entries", removed)
    return removed
