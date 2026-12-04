"""Точка входа: python run.py"""
from app import app
from config import HOST, PORT

if __name__ == "__main__":
    print(f"🚀 Сервер запущен: http://{HOST}:{PORT}")
    app.run(host=HOST, port=PORT, debug=False)
