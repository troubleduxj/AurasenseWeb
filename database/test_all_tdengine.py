#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""测试本地 TDengine 连接"""

import sys
import httpx

sys.stdout.reconfigure(encoding='utf-8')

# 测试本地 TDengine
configs = [
    {"host": "localhost", "port": 6041, "name": "本地 (localhost)"},
    {"host": "127.0.0.1", "port": 6041, "name": "本地 (127.0.0.1)"},
    {"host": "192.168.237.177", "port": 6041, "name": "远程服务器"},
]

print("=" * 60)
print("测试多个 TDengine 地址")
print("=" * 60)

for config in configs:
    host = config["host"]
    port = config["port"]
    name = config["name"]
    
    print(f"\n测试 {name} ({host}:{port})...")
    
    try:
        url = f"http://{host}:{port}/rest/sql"
        
        with httpx.Client(timeout=5) as client:
            response = client.post(
                url,
                content="SELECT SERVER_VERSION()",
                auth=("root", "taosdata")
            )
            
            if response.status_code == 200:
                result = response.json()
                version = result.get('data', [[]])[0][0] if result.get('data') else 'Unknown'
                print(f"  ✅ 连接成功！版本: {version}")
            else:
                print(f"  ❌ 连接失败: {response.status_code}")
                
    except httpx.ConnectError:
        print(f"  ❌ 无法连接")
    except httpx.TimeoutException:
        print(f"  ❌ 连接超时")
    except Exception as e:
        print(f"  ❌ 错误: {e}")

print("\n" + "=" * 60)
print("测试完成")
print("=" * 60)

