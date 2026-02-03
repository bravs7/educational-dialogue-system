"""
Chainlit Data Layer Adapter - Z OSOBNĄ KOLUMNĄ DLA PEŁNYCH ODPOWIEDZI
"""

import asyncio
from datetime import datetime
from typing import Any

import chainlit.data as cl_data
from chainlit.types import PageInfo, PaginatedResponse, Pagination, ThreadFilter
from chainlit.user import PersistedUser, User

from src.core.logger import get_logger
from src.schemas.chat_history import ChatHistoryDB

logger = get_logger(__name__)


class SQLiteDataLayer(cl_data.BaseDataLayer):
    """
    Adapter that connects Chainlit's data requirements to our custom ChatHistoryDB.
    Z OBSŁUGĄ PEŁNYCH ODPOWIEDZI (kolumna full_content).
    """

    def __init__(self):
        self.db = ChatHistoryDB()
        logger.info("SQLiteDataLayer - WITH FULL CONTENT SUPPORT")

    async def get_user(self, identifier: str) -> PersistedUser | None:
        return PersistedUser(
            id="local_user",
            identifier=identifier or "local_user",
            createdAt=datetime.now().isoformat(),
        )

    async def create_user(self, user: User) -> PersistedUser | None:
        return PersistedUser(
            id="local_user",
            identifier=user.identifier or "local_user",
            createdAt=datetime.now().isoformat(),
        )

    async def list_threads(
        self, pagination: Pagination, filters: ThreadFilter
    ) -> PaginatedResponse:
        """List threads asynchronously."""
        limit = pagination.first if pagination.first else 20
        search_query = filters.search if filters.search else ""

        if search_query:
            sessions = await asyncio.to_thread(self.db.search_sessions, search_query, limit=limit)
        else:
            sessions = await asyncio.to_thread(self.db.list_sessions, limit=limit, offset=0)

        threads = []
        for session in sessions:
            threads.append(
                {
                    "id": session.session_id,
                    "createdAt": session.created_at,
                    "name": session.title,
                    "userId": "local_user",
                    "userIdentifier": "local_user",
                    "tags": [session.teaching_mode],
                    "metadata": {"teaching_mode": session.teaching_mode},
                    "steps": [],
                    "elements": [],
                }
            )

        return PaginatedResponse(
            data=threads,
            pageInfo=PageInfo(hasNextPage=False, startCursor=None, endCursor=None),
        )

    async def get_thread(self, thread_id: str) -> dict[str, Any] | None:
        """
        Get thread details asynchronously.
        UŻYWA full_content JEŚLI ISTNIEJE (pełne odpowiedzi).
        """
        session, db_messages = await asyncio.gather(
            asyncio.to_thread(self.db.get_session, thread_id),
            asyncio.to_thread(self.db.get_session_messages, thread_id),
        )

        if not session:
            return None

        steps = []
        for i, msg in enumerate(db_messages):
            # Fallback ID generation
            s_id = msg.step_id if msg.step_id else f"msg_{thread_id}_{i}_{msg.timestamp}"

            # WAŻNE: Użyj full_content jeśli istnieje, w przeciwnym razie content
            output_content = msg.full_content if msg.full_content else msg.content

            steps.append(
                {
                    "id": s_id,
                    "threadId": thread_id,
                    "parentId": None,
                    "createdAt": msg.timestamp,
                    "type": "user_message" if msg.role == "user" else "assistant_message",
                    "name": "User" if msg.role == "user" else "Nauczyciel",
                    "output": output_content,  # PEŁNA treść
                    "metadata": msg.metadata or {},
                    "input": "",
                    "isError": False,
                    "waitForAnswer": False,
                    "feedback": None,
                }
            )

        return {
            "id": session.session_id,
            "createdAt": session.created_at,
            "name": session.title,
            "userId": "local_user",
            "userIdentifier": "local_user",
            "steps": steps,
            "tags": [session.teaching_mode],
            "metadata": {"teaching_mode": session.teaching_mode},
            "elements": [],
        }

    async def delete_thread(self, thread_id: str):
        await asyncio.to_thread(self.db.delete_session, thread_id)

    async def delete_all_user_data(self):
        """Delete all chat history."""
        await asyncio.to_thread(self.db.clear_all_data)

    async def create_thread(self, thread_dict: dict[str, Any]) -> dict[str, Any] | None:
        thread_id = thread_dict.get("id")
        title = thread_dict.get("name") or "Nowa rozmowa"
        mode = thread_dict.get("metadata", {}).get("teaching_mode", "direct")
        await asyncio.to_thread(
            self.db.create_session, session_id=thread_id, title=title, teaching_mode=mode
        )
        return thread_dict

    async def update_thread(self, thread_id: str, name: str | None = None, **kwargs):
        if name:
            await asyncio.to_thread(self.db.update_session_title, thread_id, name)

    # ============================================================
    # STEP METHODS
    # ============================================================
    async def create_step(self, step_dict: dict[str, Any]):
        await self._persist_step(step_dict)

    async def update_step(self, step_dict: dict[str, Any]):
        await self._persist_step(step_dict)

    async def _persist_step(self, step_dict: dict[str, Any]):
        """
        Zapis standardowy (może być ucięty przez Chainlit).
        Pełne odpowiedzi będą zapisane przez save_full_content().
        """
        step_type = step_dict.get("type")
        thread_id = step_dict.get("threadId")
        step_id = step_dict.get("id")
        content = step_dict.get("output", "")

        if not thread_id or not step_id:
            return

        if step_type in ["user_message", "assistant_message"]:
            role = "user" if step_type == "user_message" else "assistant"
            try:
                await asyncio.to_thread(
                    self.db.upsert_message,
                    session_id=thread_id,
                    step_id=step_id,
                    role=role,
                    content=content,  # Może być ucięty
                    metadata=step_dict.get("metadata"),
                )
            except Exception as exc:
                logger.error(f"Failed to persist step {step_id}: {exc}")

    async def save_full_content(self, session_id: str, step_id: str, full_content: str):
        """
        NOWA METODA: Zapisz PEŁNĄ odpowiedź do osobnej kolumny.
        Ta treść NIE będzie ucięta przez Chainlit.
        """
        await asyncio.to_thread(
            self.db.save_full_content,
            session_id=session_id,
            step_id=step_id,
            full_content=full_content,
        )

    # ============================================================
    # REQUIRED ABSTRACT METHODS
    # ============================================================
    async def delete_step(self, step_id: str):
        pass

    async def create_element(self, element: dict):
        pass

    async def get_element(self, element_id: str, thread_id: str | None = None):
        return None

    async def delete_element(self, element_id: str):
        pass

    async def upsert_feedback(self, feedback: dict):
        pass

    async def delete_feedback(self, feedback_id: str):
        pass

    async def get_thread_author(self, thread_id: str):
        return "local_user"

    async def build_debug_url(self):
        return ""

    async def close(self):
        pass
