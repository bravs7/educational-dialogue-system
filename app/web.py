"""
Chainlit Web Interface - NAPRAWIONY ZAPIS PEŁNYCH ODPOWIEDZI
Fix: Używamy osobnej kolumny 'full_content' w bazie danych
"""

import asyncio
import shutil
import tempfile
from pathlib import Path

import chainlit as cl
from chainlit.user import User

from src.config import get_config
from src.core.logger import get_logger, setup_logger
from src.infrastructure.chainlit_persistence import SQLiteDataLayer
from src.infrastructure.llm import OllamaLLM
from src.services.ingestion import IngestionService
from src.services.prompt_manager import PromptManager
from src.services.retrieval import RetrievalService

# Setup
setup_logger()
logger = get_logger(__name__)
config = get_config()


# ============================================================
# DATA LAYER
# ============================================================
@cl.data_layer
def get_data_layer():
    return SQLiteDataLayer()


# ============================================================
# AUTH
# ============================================================
@cl.header_auth_callback
def header_auth_callback(headers: dict) -> User | None:
    return User(identifier="local_user", metadata={"name": "User"})


# ============================================================
# SESSION
# ============================================================
async def initialize_session(teaching_mode: str = "direct") -> dict:
    components = {
        "llm": OllamaLLM(),
        "retrieval": RetrievalService(),
        "prompt_manager": PromptManager(),
        "ingestion": IngestionService(),
    }
    for name, component in components.items():
        cl.user_session.set(name, component)

    system_prompt = components["prompt_manager"].get_system_prompt(mode=teaching_mode)
    cl.user_session.set("system_prompt", system_prompt)
    cl.user_session.set("teaching_mode", teaching_mode)
    cl.user_session.set("show_sources", True)
    cl.user_session.set("score_threshold", 0.35)
    cl.user_session.set("is_first_message", True)  # Track first message for title generation
    return components


@cl.on_chat_start
async def on_chat_start():
    """Start new chat - CZYSTA SESJA."""
    thread_id = cl.context.session.thread_id
    await initialize_session("direct")
    logger.info(f"New chat started: {thread_id}")
    await send_settings_panel()


@cl.on_chat_resume
async def on_chat_resume(thread: dict):
    metadata = thread.get("metadata") or {}
    teaching_mode = metadata.get("teaching_mode", "direct")
    await initialize_session(teaching_mode)
    # Dla wznowionych chatów - nie generuj nowego tytułu
    cl.user_session.set("is_first_message", False)
    await send_settings_panel()


async def is_existing_thread(thread_id: str) -> bool:
    try:
        data_layer = get_data_layer()
        thread = await data_layer.get_thread(thread_id)
        return thread is not None
    except Exception:
        return False


async def ensure_thread_exists(thread_id: str, teaching_mode: str):
    """Lazy create thread on first message."""
    if not await is_existing_thread(thread_id):
        try:
            data_layer = get_data_layer()
            await data_layer.create_thread(
                {
                    "id": thread_id,
                    "name": "Nowa rozmowa",
                    "metadata": {"teaching_mode": teaching_mode},
                }
            )
        except Exception as e:
            logger.error(f"Failed to create thread lazily: {e}")


# ============================================================
# SETTINGS & ACTIONS
# ============================================================
async def send_settings_panel():
    current_threshold = cl.user_session.get("score_threshold", 0.35)
    settings = [
        cl.input_widget.Switch(id="socratic_mode", label="🎓 Tryb Sokratejski", initial=False),
        cl.input_widget.Slider(
            id="temperature",
            label="🌡️ Kreatywność (Temp)",
            initial=config.llm.temperature,
            min=0.0,
            max=1.0,
            step=0.1,
        ),
        cl.input_widget.Slider(
            id="top_k",
            label="📊 Ilość fragmentów",
            initial=10,
            min=1,
            max=30,
            step=1,
        ),
        cl.input_widget.Slider(
            id="score_threshold",
            label="🎚️ Próg dopasowania",
            initial=current_threshold,
            min=0.0,
            max=1.0,
            step=0.05,
        ),
        cl.input_widget.Switch(
            id="manage_files", label="📂 Pokaż/Zarządzaj plikami", initial=False
        ),
        cl.input_widget.Switch(id="clear_history", label="🗑️ Wyczyść całą historię", initial=False),
    ]
    await cl.ChatSettings(settings).send()


@cl.on_settings_update
async def on_settings_update(settings: dict):
    if settings.get("manage_files"):
        await show_files_interactive()
        settings["manage_files"] = False
        await send_settings_panel()
        return

    if settings.get("clear_history"):
        await request_clear_history()
        settings["clear_history"] = False
        await send_settings_panel()
        return

    socratic_mode = settings.get("socratic_mode", False)
    teaching_mode = "socratic" if socratic_mode else "direct"
    cl.user_session.set("teaching_mode", teaching_mode)

    new_threshold = float(settings.get("score_threshold", 0.35))
    cl.user_session.set("score_threshold", new_threshold)

    if prompt_manager := cl.user_session.get("prompt_manager"):
        system_prompt = prompt_manager.get_system_prompt(mode=teaching_mode)
        cl.user_session.set("system_prompt", system_prompt)

    if llm := cl.user_session.get("llm"):
        llm.temperature = float(settings.get("temperature", 0.7))

    if retrieval := cl.user_session.get("retrieval"):
        retrieval.top_k = int(settings.get("top_k", 10))

    mode_name = "Sokratejski 🎓" if teaching_mode == "socratic" else "Bezpośredni 💡"
    await cl.Message(content=f"⚙️ Zaktualizowano. Tryb: **{mode_name}**", author="System").send()


# ============================================================
# HISTORY MANAGEMENT
# ============================================================
async def request_clear_history():
    actions = [
        cl.Action(
            name="confirm_clear_history", value="true", label="✅ Tak, usuń wszystko", payload={}
        ),
        cl.Action(name="cancel_action", value="false", label="❌ Anuluj", payload={}),
    ]
    await cl.Message(
        content="⚠️ **CZY NA PEWNO?**\nTo usunie całą historię rozmów.",
        actions=actions,
        author="System",
    ).send()


@cl.action_callback("confirm_clear_history")
async def on_confirm_clear_history(action: cl.Action):
    data_layer = get_data_layer()
    if not data_layer:
        return

    msg = cl.Message(content="⏳ Usuwam historię...", author="System")
    await msg.send()

    await data_layer.delete_all_user_data()

    msg.content = "✅ Historia wyczyszczona. Odśwież stronę."
    await msg.update()


@cl.action_callback("cancel_action")
async def on_cancel_action(action: cl.Action):
    await cl.Message(content="Anulowano.", author="System").send()


# ============================================================
# FILE MANAGEMENT
# ============================================================
async def show_files_interactive():
    ingestion = cl.user_session.get("ingestion")
    if not ingestion:
        return

    try:
        collection = ingestion.vector_store.collection
        results = await asyncio.to_thread(collection.get, limit=10000, include=["metadatas"])
        metadatas = results.get("metadatas", [])

        if not metadatas:
            await cl.Message(content="📭 Baza wiedzy jest pusta.", author="System").send()
            return

        files = set()
        for meta in metadatas:
            if meta and "source" in meta:
                files.add(Path(meta["source"]).name)

        actions = []
        text = "📂 **Zarządzanie bazą wiedzy:**\n"
        for filename in sorted(list(files)):
            actions.append(
                cl.Action(
                    name="delete_file", label=f"🗑️ Usuń {filename}", payload={"filename": filename}
                )
            )
            text += f"- 📄 {filename}\n"

        await cl.Message(content=text, actions=actions, author="System").send()
    except Exception as e:
        await cl.Message(content=f"❌ Błąd: {str(e)}").send()


@cl.action_callback("delete_file")
async def on_delete_file(action: cl.Action):
    filename = action.payload.get("filename")
    ingestion = cl.user_session.get("ingestion")
    if not ingestion or not filename:
        return

    msg = cl.Message(content=f"⏳ Usuwam **{filename}**...", author="System")
    await msg.send()

    success = await asyncio.to_thread(ingestion.delete_document, filename)

    if success:
        msg.content = "✅ Usunięto."
        await msg.update()
        await show_files_interactive()
    else:
        msg.content = "❌ Błąd usuwania."
        await msg.update()


# ============================================================
# TITLE GENERATION - Z ANIMACJĄ
# ============================================================
async def generate_chat_title(user_query: str, thread_id: str, llm: OllamaLLM):
    """
    Generuj tytuł rozmowy na żywo z animacją (jak ChatGPT).
    Tytuł pojawia się znak po znaku w sidebarz.
    """
    try:
        # Prompt dla LLM
        title_prompt = f"""Na podstawie tego pytania użytkownika, wygeneruj KRÓTKI tytuł rozmowy (maksymalnie 6 słów, bez cudzysłowów).

Pytanie: "{user_query}"

Odpowiedz TYLKO tytułem, nic więcej. Przykłady:
- "Chrzest Polski w 966 roku"
- "Historia powstania warszawskiego"
- "Dynastia Piastów"

Tytuł:"""

        # Generuj tytuł w tle (szybko, bez opóźniania odpowiedzi)
        generated_title = await asyncio.to_thread(
            llm.generate,
            prompt=title_prompt,
            system="Jesteś pomocnym asystentem generującym krótkie tytuły rozmów.",
            stream=False,
        )

        # Oczyść tytuł
        generated_title = generated_title.strip().strip('"').strip("'").strip("`")

        # Walidacja - musi być sensowny tytuł
        if not (5 <= len(generated_title) <= 60) or any(
            c in generated_title for c in ["\n", "\r", "\t"]
        ):
            # Fallback - użyj pierwszych słów pytania
            generated_title = user_query[:45].strip()
            if len(user_query) > 45:
                generated_title += "..."

        logger.info(f"Generated title: {generated_title}")

        # ANIMACJA: Wyświetl tytuł znak po znaku
        data_layer = get_data_layer()
        if data_layer:
            # Character-by-character animation (jak ChatGPT)
            for i in range(1, len(generated_title) + 1):
                partial_title = generated_title[:i]

                # Zaktualizuj w bazie
                await data_layer.update_thread(thread_id, name=partial_title)

                # Spróbuj zaktualizować UI w real-time
                try:
                    await cl.context.emitter.send_thread_update(
                        {"id": thread_id, "name": partial_title}
                    )
                except AttributeError:
                    # Chainlit może nie wspierać real-time updates
                    # Tytuł będzie widoczny po odświeżeniu sidebaru
                    pass

                # Animacja: ~30 znaków/sekundę
                await asyncio.sleep(0.03)

            logger.info(f"Title animation complete: {generated_title}")

    except Exception as e:
        logger.error(f"Title generation failed: {e}")
        # Fallback: użyj pierwszych słów pytania
        simple_title = user_query[:45].strip()
        if len(user_query) > 45:
            simple_title += "..."
        try:
            data_layer = get_data_layer()
            if data_layer:
                await data_layer.update_thread(thread_id, name=simple_title)
        except:
            pass


# ============================================================
# MESSAGE HANDLING
# ============================================================
@cl.on_message
async def on_message(message: cl.Message):
    user_query = message.content.strip()
    thread_id = cl.context.session.thread_id

    logger.info(f"Message in thread {thread_id}: {user_query[:50]}...")

    teaching_mode = cl.user_session.get("teaching_mode", "direct")
    await ensure_thread_exists(thread_id, teaching_mode)

    if message.elements:
        await handle_file_uploads(message.elements)
        if not user_query:
            return

    if not user_query:
        return

    if user_query.lower() in ["/files", "/pliki"]:
        await show_files_interactive()
        return

    await process_and_respond(user_query)


async def process_and_respond(user_query: str):
    """Prosta logika z zapisem pełnych odpowiedzi."""
    llm = cl.user_session.get("llm")
    retrieval = cl.user_session.get("retrieval")
    prompt_manager = cl.user_session.get("prompt_manager")
    system_prompt = cl.user_session.get("system_prompt")
    show_sources = cl.user_session.get("show_sources", True)
    score_threshold = cl.user_session.get("score_threshold", 0.35)
    thread_id = cl.context.session.thread_id

    if not all([llm, retrieval, prompt_manager, system_prompt]):
        await cl.Message(content="❌ Błąd sesji.", author="System").send()
        return

    # Generuj tytuł dla pierwszej wiadomości
    is_first_message = cl.user_session.get("is_first_message", True)
    if is_first_message:
        # Pokaż tymczasowy tytuł natychmiast (z pierwszych słów)
        temp_title = user_query[:40].strip()
        if len(user_query) > 40:
            temp_title += "..."
        try:
            data_layer = get_data_layer()
            if data_layer:
                await data_layer.update_thread(thread_id, name=temp_title)
        except:
            pass

        # Uruchom generowanie pełnego tytułu w tle (z animacją)
        asyncio.create_task(generate_chat_title(user_query, thread_id, llm))
        cl.user_session.set("is_first_message", False)

    msg = cl.Message(content="", author="Nauczyciel")
    await msg.send()

    try:
        # Szukaj w bazie
        msg.content = "🔍 Szukam w bazie wiedzy..."
        await msg.update()

        top_k = getattr(retrieval, "top_k", 10)

        results = await asyncio.to_thread(
            retrieval.retrieve,
            user_query,
            top_k=top_k,
            score_threshold=score_threshold,
        )

        # Użyj kontekstu jeśli znaleziono
        if results:
            logger.info(f"Found {len(results)} relevant chunks")
            context = retrieval.format_context(results)
            user_message = prompt_manager.format_user_message(user_query, context)
        else:
            logger.info("No relevant chunks - responding without context")
            user_message = user_query

        # Generuj odpowiedź
        msg.content = ""
        await msg.update()

        full_response = ""
        async for chunk in stream_llm_response(llm, user_message, system_prompt, max_tokens=4096):
            full_response += chunk
            msg.content = full_response
            await msg.update()

        # Dodaj źródła
        if results and show_sources:
            sources_text = format_sources(results)
            if sources_text:
                full_response += "\n\n---\n\n📚 **Źródła:**\n\n" + sources_text
                msg.content = full_response
                await msg.update()

        # KRYTYCZNE: Zapisz PEŁNĄ odpowiedź do osobnej kolumny
        # Musimy poczekać aż Chainlit zakończy swój zapis, wtedy nadpisujemy
        await asyncio.sleep(0.5)  # Poczekaj na Chainlit

        try:
            data_layer = get_data_layer()
            if data_layer and msg.id:
                logger.info(f"💾 Saving FULL response to DB ({len(full_response)} chars)")
                await data_layer.save_full_content(
                    session_id=thread_id, step_id=msg.id, full_content=full_response
                )
                logger.info("✅ Full response saved")
        except Exception as e:
            logger.error(f"Failed to save full response: {e}", exc_info=True)

    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)
        msg.content = f"❌ Błąd: {str(e)}"
        await msg.update()


async def stream_llm_response(llm, user_message: str, system_prompt: str, max_tokens: int = 4096):
    """Generuj odpowiedź z zadanym limitem tokenów."""
    original_max_tokens = llm.max_tokens
    llm.max_tokens = max_tokens

    try:
        response = await asyncio.to_thread(
            llm.generate, prompt=user_message, system=system_prompt, stream=False
        )

        chunk_size = 5
        for i in range(0, len(response), chunk_size):
            yield response[i : i + chunk_size]
            await asyncio.sleep(0.003)
    finally:
        llm.max_tokens = original_max_tokens


def format_sources(results: list) -> str:
    if not results:
        return ""
    sources = []
    for i, (_, meta, score) in enumerate(results, 1):
        filename = Path(meta.get("source", "Unknown")).name
        page = meta.get("page", "?")
        sources.append(f"{i}. **{filename}** (str. {page}, {int(score * 100)}%)")
    return "\n".join(sources)


async def handle_file_uploads(elements: list):
    pdf_files = [el for el in elements if el.name.lower().endswith(".pdf")]
    if not pdf_files:
        return

    msg = cl.Message(content="📥 Przetwarzam...", author="System")
    await msg.send()

    ingestion = cl.user_session.get("ingestion")
    total = 0

    if ingestion:
        for file in pdf_files:
            try:
                temp_path = Path(tempfile.gettempdir()) / file.name
                if hasattr(file, "path") and file.path:
                    shutil.copy(file.path, temp_path)
                    chunks = await asyncio.to_thread(ingestion.ingest_pdf, temp_path)
                    total += chunks
                    temp_path.unlink()
            except Exception:
                pass

    msg.content = f"✅ Gotowe ({total} fragmentów)."
    await msg.update()
