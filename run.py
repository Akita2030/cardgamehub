#!/usr/bin/env python3
"""
Скрипт для запуска CardGameHub приложения
"""

import uvicorn
import os
from app.core.config import settings


def main():
    """Основная функция запуска"""
    print(f" Запуск {settings.PROJECT_NAME} v{settings.VERSION}")
    print(f" API документация: http://localhost:8000/docs")
    print(f" Health check: http://localhost:8000/health")
    
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level=settings.LOG_LEVEL.lower()
    )


if __name__ == "__main__":
    main() 