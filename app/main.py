# Enhanced from google/adk-docs streaming websocket example:
# https://github.com/google/adk-docs/blob/main/examples/python/snippets/streaming/adk-streaming-ws/app/main.py
#
# Enhancements:
# - Adds per-turn synchronization via turn_id
# - Emits separate websocket message types:
#     llm_chunk_audio, llm_chunk_transcript, llm_chunk_text, ui_widget, turn_start, turn_complete
# - Widget JSON is generated only via tools and emitted only via ui_widget (never in transcript/text)
# - Supports TEXT input with TEXT response modality (optional) or with AUDIO+transcript mode

import os
import json
import base64
import uuid
import asyncio
import warnings
import logging
from pathlib import Path
from typing import Any, Dict, Optional, Tuple
from datetime import datetime

from dotenv import load_dotenv
from fastapi import FastAPI, WebSocket
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.websockets import WebSocketDisconnect

from google.genai import types
from google.genai.types import Content, Part, Blob

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.adk.agents.live_request_queue import LiveRequestQueue
from google.adk.agents.run_config import RunConfig, StreamingMode

from google_search_agent.agent import root_agent

warnings.filterwarnings("ignore", category=UserWarning, module="pydantic")
load_dotenv()

# Configure comprehensive logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - [%(funcName)s] - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
    handlers=[
        logging.StreamHandler()  # Ensure output to console
    ]
)
# Get root logger and set level to INFO
root_logger = logging.getLogger()
root_logger.setLevel(logging.INFO)

logger = logging.getLogger(__name__)
logger.info("=" * 80)
logger.info("APPLICATION STARTUP")
logger.info(f"Timestamp: {datetime.now().isoformat()}")
logger.info(f"App Name: adk-streaming-ws-widget")
logger.info("=" * 80)

APP_NAME = "adk-streaming-ws-widget"
STATIC_DIR = Path("static")

logger.info(f"Static directory: {STATIC_DIR.resolve()}")

# Runner + session service
logger.info("Initializing InMemorySessionService...")
session_service = InMemorySessionService()
logger.info("InMemorySessionService initialized")

logger.info(f"Initializing Runner with agent: root_agent, model: {root_agent.model}")
runner = Runner(agent=root_agent, app_name=APP_NAME, session_service=session_service)
logger.info(f"Runner initialized successfully with {len(root_agent.tools)} tools")

def _json(obj: Any) -> str:
    return json.dumps(obj, ensure_ascii=False)

def _looks_like_json(text: str) -> bool:
    t = (text or "").strip()
    return (t.startswith("{") and t.endswith("}")) or (t.startswith("[") and t.endswith("]"))

def _merge_state_delta(state: Dict[str, Any], state_delta: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    if not state_delta:
        return state
    # shallow merge + nested merge for dicts
    for k, v in state_delta.items():
        if isinstance(v, dict) and isinstance(state.get(k), dict):
            state[k] = {**state[k], **v}
        else:
            state[k] = v
    return state

def _extract_audio_inline_b64(event_dict: Dict[str, Any]) -> Optional[str]:
    # ADK events may include inline audio data in event["content"]["parts"][0]["inline_data"]["data"]
    try:
        content = event_dict.get("content") or {}
        parts = content.get("parts") or []
        if not parts:
            return None
        inline = parts[0].get("inline_data") or parts[0].get("inlineData")  # defensive
        if not inline:
            return None
        data = inline.get("data")
        if not data:
            return None
        # some SDKs already b64; some provide bytes; normalize to str
        if isinstance(data, bytes):
            return base64.b64encode(data).decode("utf-8")
        return data
    except Exception:
        return None

def _extract_text_delta(event_dict: Dict[str, Any]) -> Optional[str]:
    # Extract incremental text delta if present
    try:
        content = event_dict.get("content") or {}
        parts = content.get("parts") or []
        if not parts:
            return None
        txt = parts[0].get("text")
        return txt
    except Exception:
        return None

def _extract_output_transcription(event_dict: Dict[str, Any]) -> Optional[str]:
    # Some events include output transcription in event_dict["output_audio_transcription"]["text"]
    try:
        oat = event_dict.get("output_audio_transcription") or event_dict.get("outputAudioTranscription")
        if not oat:
            return None
        return oat.get("text")
    except Exception:
        return None

async def send_keepalive(websocket: WebSocket, interval: float = 25.0):
    """Send periodic keepalive pings to keep WebSocket alive during idle periods."""
    try:
        while True:
            await asyncio.sleep(interval)
            try:
                await websocket.send_json({
                    "type": "keepalive",
                    "timestamp": str(asyncio.get_event_loop().time()),
                })
                logger.info("Sent keepalive ping")
            except Exception as e:
                logger.info(f"Keepalive send failed: {e}")
                break
    except asyncio.CancelledError:
        pass

async def start_agent_session(user_id: str, *, response_modality: str) -> Tuple[Any, LiveRequestQueue]:
    logger.info(f"Starting agent session - user_id: {user_id}, response_modality: {response_modality}")
    session_id = f"{APP_NAME}_{user_id}"
    
    logger.info(f"Retrieving or creating session - session_id: {session_id}")
    session = await runner.session_service.get_session(app_name=APP_NAME, user_id=user_id, session_id=session_id)
    if not session:
        logger.info(f"Session not found, creating new session")
        session = await runner.session_service.create_session(app_name=APP_NAME, user_id=user_id, session_id=session_id)
        logger.info(f"New session created - session_id: {session.id}")
    else:
        logger.info(f"Existing session retrieved - session_id: {session.id}")

    model_name = root_agent.model if isinstance(root_agent.model, str) else root_agent.model.model
    is_native_audio = "native-audio" in str(model_name).lower()
    logger.info(f"Model: {model_name}, is_native_audio: {is_native_audio}")

    modality = "AUDIO" if (response_modality == "AUDIO" or is_native_audio) else "TEXT"
    logger.info(f"Response modality resolved to: {modality}")

    run_config = RunConfig(
        streaming_mode=StreamingMode.BIDI,
        response_modalities=[modality],
        session_resumption=types.SessionResumptionConfig(),
        output_audio_transcription=types.AudioTranscriptionConfig() if (modality == "AUDIO") else None,
    )
    logger.info(f"RunConfig created - streaming_mode: BIDI, modality: {modality}")

    live_request_queue = LiveRequestQueue()
    logger.info("LiveRequestQueue created")
    
    logger.info(f"Starting runner.run_live() - session_id: {session.id}")
    live_events = runner.run_live(
        user_id=user_id,
        session_id=session.id,
        live_request_queue=live_request_queue,
        run_config=run_config,
    )
    logger.info(f"Agent session started successfully")
    return live_events, live_request_queue

async def agent_to_client_messaging(websocket: WebSocket, live_events, *, response_modality: str, turn_state: Dict[str, Any]):
    """Downstream: agent -> client"""
    logger.info(f"Starting agent_to_client_messaging - response_modality: {response_modality}")
    state: Dict[str, Any] = {}

    async for event in live_events:
        ed = event.model_dump(exclude_none=True, by_alias=True)
        logger.info(f"Event received - type: {ed.get('type', 'unknown')}, partial: {ed.get('partial', False)}")

        # Merge state deltas for ui.widget_payload
        state = _merge_state_delta(state, ed.get("state_delta"))
        ui_state = (state.get("ui") or {})
        widget_payload = ui_state.get("widget_payload")

        turn_id = turn_state.get("turn_id")
        input_modality = turn_state.get("input_modality")

        # AUDIO chunks - only send if response_modality is AUDIO
        audio_b64 = _extract_audio_inline_b64(ed)
        if audio_b64 and response_modality == "AUDIO":
            logger.info(f"Sending audio chunk - turn_id: {turn_id}, size: {len(audio_b64)}, modality: {response_modality}")
            await websocket.send_text(_json({
                "type": "llm_chunk_audio",
                "turn_id": turn_id,
                "data": audio_b64,
                "partial": bool(ed.get("partial", False)),
            }))
        elif audio_b64 and response_modality != "AUDIO":
            logger.info(f"Suppressing audio chunk for TEXT modality - turn_id: {turn_id}")

        # Transcript vs text deltas
        if response_modality == "AUDIO":
            tr = _extract_output_transcription(ed)
            if tr and not _looks_like_json(tr):
                logger.info(f"Sending transcript - turn_id: {turn_id}, length: {len(tr)}")
                await websocket.send_text(_json({
                    "type": "llm_chunk_transcript",
                    "turn_id": turn_id,
                    "delta": tr,
                    "partial": bool(ed.get("partial", False)),
                }))
        else:
            txt = _extract_text_delta(ed)
            if txt and not _looks_like_json(txt):
                logger.info(f"Sending text chunk - turn_id: {turn_id}, length: {len(txt)}")
                await websocket.send_text(_json({
                    "type": "llm_chunk_text",
                    "turn_id": turn_id,
                    "delta": txt,
                    "partial": bool(ed.get("partial", False)),
                }))

        if ed.get("turn_complete"):
            logger.info(f"Turn complete - turn_id: {turn_id}, has_widget: {bool(widget_payload)}")
            if widget_payload:
                logger.info(f"Widget payload structure: {widget_payload}")
                widget_type = widget_payload.get("widget_type")
                payload = widget_payload.get("payload")
                logger.info(f"Sending widget - widget_type: {widget_type}, payload_keys: {list(payload.keys()) if isinstance(payload, dict) else 'N/A'}, turn_id: {turn_id}")
                await websocket.send_text(_json({
                    "type": "ui_widget",
                    "turn_id": turn_id,
                    "widget_type": widget_type,
                    "payload": payload,
                }))
                logger.info(f"Widget sent successfully")

            await websocket.send_text(_json({
                "type": "turn_complete",
                "turn_id": turn_id,
                "input_modality": input_modality,
                "has_widget": bool(widget_payload),
            }))
            logger.info(f"Turn complete message sent")
            # reset
            turn_state["turn_id"] = None
            turn_state["input_modality"] = None

async def client_to_agent_messaging(websocket: WebSocket, live_request_queue: LiveRequestQueue, turn_state: Dict[str, Any]):
    """Upstream: client -> agent. Baseline-compatible {mime_type,data} messages with added turn sync."""
    logger.info("Starting client_to_agent_messaging")
    while True:
        try:
            message_json = await websocket.receive_text()
        except Exception as e:
            logger.error(f"Failed to receive message: {e}")
            break
        
        try:
            msg = json.loads(message_json)
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON message: {e}")
            continue

        # Optional: support "init" message to switch response modality at runtime (client should reconnect to change)
        msg_type = msg.get("type")
        if msg_type == "close":
            logger.info("Client sent close message")
            live_request_queue.close()
            return
        
        # Skip keepalive/ping messages
        if msg_type in ["keepalive", "ping"]:
            logger.info(f"Received {msg_type} message")
            continue

        mime_type = msg.get("mime_type")
        data = msg.get("data")
        logger.info(f"Received message - mime_type: {mime_type}, data_length: {len(data) if data else 0}")

        # Begin a new turn if needed
        if turn_state.get("turn_id") is None:
            turn_state["turn_id"] = msg.get("turn_id") or str(uuid.uuid4())
            turn_state["input_modality"] = "AUDIO" if mime_type == "audio/pcm" else "TEXT"
            logger.info(f"New turn started - turn_id: {turn_state['turn_id']}, input_modality: {turn_state['input_modality']}")
            await websocket.send_text(_json({
                "type": "turn_start",
                "turn_id": turn_state["turn_id"],
                "input_modality": turn_state["input_modality"],
            }))

        if mime_type == "text/plain":
            logger.info(f"Processing text message - length: {len(data) if data else 0}")
            content = Content(role="user", parts=[Part.from_text(text=data)])
            live_request_queue.send_content(content=content)
        elif mime_type == "audio/pcm":
            logger.info(f"Processing audio message - encoded_length: {len(data) if data else 0}")
            decoded = base64.b64decode(data)
            logger.info(f"Audio decoded - raw_length: {len(decoded)} bytes")
            live_request_queue.send_realtime(Blob(data=decoded, mime_type=mime_type))
        else:
            logger.warning(f"Unsupported mime type: {mime_type}")
            raise ValueError(f"Mime type not supported: {mime_type}")

app = FastAPI()
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

@app.get("/")
async def root():
    return FileResponse(os.path.join(STATIC_DIR, "index.html"))

@app.websocket("/ws/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: int, response_modality: str = "AUDIO"):
    await websocket.accept()
    user_id_str = str(user_id)
    logger.info("=" * 80)
    logger.info(f"WebSocket connected: user_id={user_id_str}, response_modality={response_modality}")
    logger.info("=" * 80)

    # Shared turn state for sync
    turn_state = {"turn_id": None, "input_modality": None}

    try:
        live_events, live_request_queue = await start_agent_session(user_id_str, response_modality=response_modality.upper())
    except Exception as e:
        logger.error(f"Failed to start agent session: {e}", exc_info=True)
        await websocket.send_text(_json({
            "type": "error",
            "message": f"Failed to start session: {str(e)}",
        }))
        await websocket.close(code=1008, reason="Session startup failed")
        return

    logger.info("Sending server_ready message to client")
    await websocket.send_text(_json({
        "type": "server_ready",
        "user_id": user_id_str,
        "response_modality": response_modality.upper(),
        "protocol": {
            "client_send": "JSON {mime_type:'text/plain'|'audio/pcm', data:'...', turn_id?}",
            "server_send": "turn_start, llm_chunk_audio, llm_chunk_transcript|llm_chunk_text, ui_widget, turn_complete, keepalive"
        }
    }))

    logger.info("Launching messaging tasks - agent_to_client, client_to_agent, keepalive")
    agent_to_client_task = asyncio.create_task(agent_to_client_messaging(websocket, live_events, response_modality=response_modality.upper(), turn_state=turn_state))
    client_to_agent_task = asyncio.create_task(client_to_agent_messaging(websocket, live_request_queue, turn_state))
    keepalive_task = asyncio.create_task(send_keepalive(websocket, interval=25.0))

    try:
        tasks = [agent_to_client_task, client_to_agent_task, keepalive_task]
        done, pending = await asyncio.wait(tasks, return_when=asyncio.FIRST_EXCEPTION)
        for task in done:
            if task.exception() is not None:
                logger.error(f"Task exception: {task.exception()}", exc_info=True)
                raise task.exception()
    except WebSocketDisconnect:
        logger.info(f"WebSocket disconnected: user_id={user_id_str}")
    except Exception as e:
        logger.error(f"WebSocket error: {e}", exc_info=True)
    finally:
        logger.info(f"Cleaning up WebSocket: user_id={user_id_str}")
        live_request_queue.close()
        for task in [agent_to_client_task, client_to_agent_task, keepalive_task]:
            if not task.done():
                task.cancel()
                try:
                    await task
                except asyncio.CancelledError:
                    pass
        logger.info(f"WebSocket cleanup complete: user_id={user_id_str}")
        logger.info("=" * 80)
