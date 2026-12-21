#!/bin/bash
# Backend peeche, frontend aage - ek hi link par poori app
cd /app/backend
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 &
cd /app/frontend
PORT=${PORT:-7860} HOSTNAME=0.0.0.0 node server.js
