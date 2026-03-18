#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
诊断脚本 - 检查服务状态
"""

import subprocess
import sys

def check_port(port):
    """检查端口是否被监听"""
    try:
        result = subprocess.run(
            ['netstat', '-ano'],
            capture_output=True,
            text=True,
            timeout=5
        )
        return f':{port}' in result.stdout
    except:
        return False

def check_process(name):
    """检查进程是否运行"""
    try:
        result = subprocess.run(
            ['tasklist'],
            capture_output=True,
            text=True,
            timeout=5
        )
        return name.lower() in result.stdout.lower()
    except:
        return False

print("=" * 60)
print("Service Status Check")
print("=" * 60)

# 检查端口
print("\n[Port Check]")
print(f"  Port 8001 (Backend):  {'OK' if check_port(8001) else 'NOT LISTENING'}")
print(f"  Port 6379 (Redis):    {'OK' if check_port(6379) else 'NOT LISTENING'}")
print(f"  Port 5555 (Flower):   {'OK' if check_port(5555) else 'NOT LISTENING'}")

# 检查进程
print("\n[Process Check]")
print(f"  Python processes:     {'OK' if check_process('python') else 'NONE'}")
print(f"  Uvicorn:              {'OK' if check_process('uvicorn') else 'NONE'}")
print(f"  Celery:               {'OK' if check_process('celery') else 'NONE'}")

print("\n" + "=" * 60)
print("\nRecommendation:")
if not check_port(8001):
    print("  Backend is NOT running!")
    print("  Please start backend manually:")
    print("    python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8001")
else:
    print("  All services are running normally.")
