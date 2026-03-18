#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""测试 TDengine 连接"""

import sys
import httpx

sys.stdout.reconfigure(encoding='utf-8')

# TDengine 配置
TDENGINE_HOST = "192.168.237.177"
TDENGINE_PORT = 6041
TDENGINE_USER = "root"
TDENGINE_PASSWORD = "taosdata"
TDENGINE_DATABASE = "hlzg_db"

print("=" * 60)
print("测试 TDengine 连接")
print("=" * 60)
print(f"主机: {TDENGINE_HOST}:{TDENGINE_PORT}")
print(f"数据库: {TDENGINE_DATABASE}")
print(f"用户: {TDENGINE_USER}")
print("=" * 60)

try:
    # 测试连接
    print("\n1. 测试基本连接...")
    url = f"http://{TDENGINE_HOST}:{TDENGINE_PORT}/rest/sql"
    
    with httpx.Client(timeout=10) as client:
        response = client.post(
            url,
            content="SELECT SERVER_VERSION()",
            auth=(TDENGINE_USER, TDENGINE_PASSWORD)
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ 连接成功")
            print(f"TDengine 版本: {result.get('data', [[]])[0]}")
        else:
            print(f"❌ 连接失败: {response.status_code}")
            print(f"响应: {response.text}")
            sys.exit(1)
    
    # 测试数据库
    print(f"\n2. 测试数据库 {TDENGINE_DATABASE}...")
    url_with_db = f"http://{TDENGINE_HOST}:{TDENGINE_PORT}/rest/sql/{TDENGINE_DATABASE}"
    
    with httpx.Client(timeout=10) as client:
        # 查询超级表
        response = client.post(
            url_with_db,
            content="SHOW STABLES",
            auth=(TDENGINE_USER, TDENGINE_PASSWORD)
        )
        
        if response.status_code == 200:
            result = response.json()
            stables = result.get('data', [])
            
            print(f"✅ 数据库访问成功")
            print(f"找到 {len(stables)} 个超级表:")
            
            if stables:
                for stable in stables:
                    print(f"  - {stable[0]}")
            else:
                print("  ⚠️ 数据库中没有超级表")
                print("\n提示：请先在 TDengine 中创建超级表")
                print("示例 SQL:")
                print("  CREATE STABLE st_device (ts TIMESTAMP, value FLOAT) TAGS (device_code NCHAR(50));")
        else:
            print(f"❌ 数据库访问失败: {response.status_code}")
            print(f"响应: {response.text}")
            
except httpx.ConnectError:
    print(f"❌ 连接失败: 无法连接到 {TDENGINE_HOST}:{TDENGINE_PORT}")
    print("\n可能的原因:")
    print("  1. TDengine 服务未启动")
    print("  2. 网络不通（防火墙/网络配置）")
    print("  3. IP 地址或端口错误")
except httpx.TimeoutException:
    print(f"❌ 连接超时")
    print("\n可能的原因:")
    print("  1. TDengine 服务响应慢")
    print("  2. 网络延迟高")
except Exception as e:
    print(f"❌ 错误: {e}")
    import traceback
    traceback.print_exc()

