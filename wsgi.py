#!/usr/bin/env python
"""
Wrapper script to start the FastAPI app from the root directory.
Changes to version1 directory and runs gunicorn with uvicorn worker.
"""
import os
import sys
import subprocess

# Change to version1 directory
os.chdir(os.path.join(os.path.dirname(__file__), 'version1'))

# Run gunicorn
subprocess.call([
    'gunicorn',
    '-w', '4',
    '-k', 'uvicorn.workers.UvicornWorker',
    'main:app',
    '--log-file', '-'
])
