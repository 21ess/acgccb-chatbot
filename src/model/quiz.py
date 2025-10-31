import asyncio
from datetime import datetime
import collections
from typing import Optional


class Quiz:
    def __init__(self, chat_id: int, user_id: int):
        self.chat_id = chat_id  # 创建者所在的群组/聊天 id
        self.user_id = user_id  # 创建者 id
        self.description = ""  # 问题描述
        self.answer = ""  # 问题答案
        self.photo_id = ""  # 图片 id(telegram)
        self.tags = []  # 标签
        self.hint = []  # 提示
        self.created_at = datetime.now()  # 创建时间
        self.like = 0  # 当前问题的点赞数
        self.state = 0  # 0: build 1: guess 2: bingo 3: over(nobody answered right, but game over)

    def __repr__(self):
        return f"<Quiz '{self.description[:20]}...' in chat={self.chat_id}>"

    def is_completed(self) -> bool:
        return bool(self.description and self.answer)


class QuizDict(collections.UserDict):
    _instance = None
    _initialized = False
    _lock = None

    def __init__(self):
        if not self._initialized:
            super().__init__()
            self._lock = asyncio.Lock()
            self.__class__._initialized = True

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(QuizDict, cls).__new__(cls)
        return cls._instance

    async def get(self, key: int, default=None) -> Optional[Quiz]:
        async with self._lock:
            return self.data.get(key, default)

    async def set(self, key: int, value: Quiz):
        async with self._lock:
            self.data[key] = value

    async def delete(self, key: int) -> bool:
        async with self._lock:
            if key in self.data:
                del self.data[key]
                return True
            return False

    async def update_quiz(self, key: int, **fields):
        async with self._lock:
            if key in self.data:
                quiz = self.data[key]
                for k, v in fields.items():
                    if hasattr(quiz, k):
                        setattr(quiz, k, v)
