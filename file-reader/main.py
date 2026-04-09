"""
FastAPI приложение для чтения файлов из директории /data/
Предназначено для работы в Docker контейнере file-reader
"""

import os
from pathlib import Path
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse

# Константы
DATA_DIR = Path("/data")
APP_TITLE = "File Reader API"
APP_VERSION = "1.0.0"


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Управление жизненным циклом приложения.
    Проверяет наличие директории /data/ при запуске.
    """
    if not DATA_DIR.exists():
        print(f"ВНИМАНИЕ: Директория {DATA_DIR} не существует. Создаю...")
        DATA_DIR.mkdir(parents=True, exist_ok=True)
    else:
        print(f"Директория {DATA_DIR} готова к работе")
    
    yield  # Приложение работает
    
    # Код при завершении приложения (если нужно)
    # Можно оставить пустым или добавить очистку ресурсов


# Создаем экземпляр FastAPI приложения
app = FastAPI(
    title=APP_TITLE,
    version=APP_VERSION,
    description="API для чтения файлов из директории /data/ внутри Docker контейнера",
    lifespan=lifespan
)


@app.get("/")
async def root():
    """Корневой эндпоинт с информацией о приложении"""
    return {
        "app": APP_TITLE,
        "version": APP_VERSION,
        "endpoints": {
            "/files": "GET - получить список всех файлов в /data/",
            "/read/{filename}": "GET - прочитать содержимое файла из /data/",
            "/health": "GET - проверка работоспособности"
        }
    }


@app.get("/health")
async def health_check():
    """Проверка работоспособности приложения"""
    data_dir_exists = DATA_DIR.exists()
    data_dir_writable = os.access(DATA_DIR, os.W_OK) if data_dir_exists else False
    
    return {
        "status": "ok" if data_dir_exists and data_dir_writable else "degraded",
        "data_directory": {
            "path": str(DATA_DIR),
            "exists": data_dir_exists,
            "writable": data_dir_writable
        }
    }


@app.get("/files")
async def list_files():
    """
    Возвращает список всех файлов в директории /data/
    
    Returns:
        JSON: {"files": ["file1.txt", "file2.txt", ...]}
    """
    try:
        # Проверяем существование директории
        if not DATA_DIR.exists():
            return JSONResponse(
                status_code=200,
                content={"files": [], "warning": f"Директория {DATA_DIR} не существует"}
            )
        
        # Получаем список только файлов (исключаем директории)
        files = []
        for item in DATA_DIR.iterdir():
            if item.is_file():
                files.append(item.name)
        
        # Сортируем список файлов по алфавиту
        files.sort()
        
        return {"files": files}
        
    except PermissionError:
        raise HTTPException(
            status_code=403,
            detail={"error": "permission_denied", "message": f"Нет прав на чтение директории {DATA_DIR}"}
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={"error": "internal_error", "message": str(e)}
        )


@app.get("/read/{filename}")
async def read_file(filename: str):
    """
    Читает содержимое файла из директории /data/
    
    Args:
        filename (str): Имя файла для чтения
        
    Returns:
        JSON: {"filename": "test.txt", "content": "содержимое файла"}
        
    Raises:
        HTTPException 404: Если файл не найден
        HTTPException 403: Если нет прав на чтение файла
        HTTPException 400: Если указана директория вместо файла
    """
    try:
        # Формируем полный путь к файлу
        file_path = DATA_DIR / filename
        
        # Проверяем существование файла
        if not file_path.exists():
            raise HTTPException(
                status_code=404,
                detail={"error": "file_not_found", "filename": filename}
            )
        
        # Проверяем, что это файл, а не директория
        if not file_path.is_file():
            raise HTTPException(
                status_code=400,
                detail={"error": "not_a_file", "filename": filename, "message": "Указанный путь является директорией"}
            )
        
        # Проверяем права на чтение
        if not os.access(file_path, os.R_OK):
            raise HTTPException(
                status_code=403,
                detail={"error": "permission_denied", "filename": filename, "message": "Нет прав на чтение файла"}
            )
        
        # Читаем содержимое файла
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
        except UnicodeDecodeError:
            # Если файл не в UTF-8, пробуем читать как бинарный и конвертируем
            with open(file_path, 'rb') as f:
                content = f.read().decode('latin-1', errors='replace')
        
        return {
            "filename": filename,
            "content": content,
            "size": len(content),
            "path": str(file_path)
        }
        
    except HTTPException:
        raise
    except PermissionError:
        raise HTTPException(
            status_code=403,
            detail={"error": "permission_denied", "filename": filename, "message": "Нет прав на чтение файла"}
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={"error": "internal_error", "filename": filename, "message": str(e)}
        )


# Для отладки при прямом запуске (без Docker)
if __name__ == "__main__":
    import uvicorn
    
    print("=" * 50)
    print("Запуск File Reader API в режиме отладки...")
    print(f"Директория для файлов: {DATA_DIR.absolute()}")
    print("=" * 50)
    
    # Создаем тестовую директорию при локальном запуске
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    
    # Создаем тестовый файл для демонстрации
    test_file = DATA_DIR / "test.txt"
    if not test_file.exists():
        test_file.write_text("Это тестовый файл для проверки работы API", encoding='utf-8')
        print(f"Создан тестовый файл: {test_file}")
    
    print(f"API доступен по адресу: http://localhost:8001")
    print(f"Документация Swagger: http://localhost:8001/docs")
    print("=" * 50)
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8001,
        reload=True
    )