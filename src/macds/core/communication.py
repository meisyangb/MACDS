"""Communication Hub for MACDS."""

import asyncio
from collections import defaultdict
from typing import Any, Callable, Optional
from datetime import datetime

from macds.core.message import Message, MessageType


class CommunicationHub:
    def __init__(self, redis_url: Optional[str] = None):
        self.redis_url = redis_url
        self._subscribers: dict[str, list[Callable]] = defaultdict(list)
        self._message_queue: asyncio.Queue = asyncio.Queue()
        self._agent_handlers: dict[str, Callable] = {}
        self._history: list[Message] = []
        self._max_history = 1000
        self._running = False

    def register_agent(self, agent_id: str, handler: Callable) -> None:
        self._agent_handlers[agent_id] = handler

    def unregister_agent(self, agent_id: str) -> None:
        if agent_id in self._agent_handlers:
            del self._agent_handlers[agent_id]

    def subscribe(self, message_type: MessageType, handler: Callable) -> None:
        self._subscribers[message_type.value].append(handler)

    async def send(self, message: Message) -> None:
        self._history.append(message)
        if len(self._history) > self._max_history:
            self._history = self._history[-self._max_history:]

        await self._message_queue.put(message)

        for handler in self._subscribers.get(message.message_type.value, []):
            try:
                if asyncio.iscoroutinefunction(handler):
                    await handler(message)
                else:
                    handler(message)
            except Exception as e:
                print(f"Error in subscriber handler: {e}")

    async def _process_messages(self) -> None:
        while self._running:
            try:
                message = await asyncio.wait_for(
                    self._message_queue.get(),
                    timeout=1.0
                )
                await self._deliver_message(message)
            except asyncio.TimeoutError:
                continue
            except Exception as e:
                print(f"Error processing message: {e}")

    async def _deliver_message(self, message: Message) -> None:
        receiver = message.receiver
        if receiver in self._agent_handlers:
            handler = self._agent_handlers[receiver]
            try:
                if asyncio.iscoroutinefunction(handler):
                    await handler(message)
                else:
                    handler(message)
            except Exception as e:
                print(f"Error delivering message to {receiver}: {e}")

    async def broadcast(self, sender: str, message_type: MessageType, payload: dict) -> None:
        for agent_id in self._agent_handlers:
            msg = Message(
                sender=sender,
                receiver=agent_id,
                message_type=message_type,
                payload=payload,
            )
            await self.send(msg)

    async def start(self) -> None:
        self._running = True
        asyncio.create_task(self._process_messages())

    async def stop(self) -> None:
        self._running = False

    def get_history(
        self,
        sender: Optional[str] = None,
        receiver: Optional[str] = None,
        message_type: Optional[MessageType] = None,
        limit: int = 100,
    ) -> list[Message]:
        messages = self._history
        if sender:
            messages = [m for m in messages if m.sender == sender]
        if receiver:
            messages = [m for m in messages if m.receiver == receiver]
        if message_type:
            messages = [m for m in messages if m.message_type == message_type]
        return messages[-limit:]

    def get_stats(self) -> dict[str, Any]:
        return {
            "total_messages": len(self._history),
            "registered_agents": list(self._agent_handlers.keys()),
            "queue_size": self._message_queue.qsize(),
            "running": self._running,
        }
