#!/usr/bin/env bash
cd version1
exec gunicorn -w 4 -k uvicorn.workers.UvicornWorker main:app --log-file -
