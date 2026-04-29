#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""测试数据源API"""

import sys
import requests

sys.stdout.reconfigure(encoding='utf-8')

# 测试API端点
base_url = "http://localhost:8001"
api_path = "/api/v2/datasources"

print("=" * 60)
print("测试数据源 API")
print("=" * 60)

try:
    # 测试1: 获取数据源列表
    print(f"\n1. 测试 GET {api_path}")
    print("-" * 60)
    
    response = requests.get(
        f"{base_url}{api_path}",
        params={
            "datasource_type": "tdengine",
            "is_active": True,
            "page_size": 100
        },
        timeout=10
    )
    
    print(f"状态码: {response.status_code}")
    print(f"响应头: {dict(response.headers)}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ 请求成功")
        print(f"返回数据: {data}")
        
        if data.get('success'):
            datasources = data.get('data', [])
            print(f"\n找到 {len(datasources)} 个 TDengine 数据源:")
            for ds in datasources:
                print(f"  - {ds.get('name')} ({ds.get('datasource_code')})")
        else:
            print(f"❌ 业务错误: {data.get('message')}")
    else:
        print(f"❌ HTTP 错误: {response.status_code}")
        print(f"响应内容: {response.text[:500]}")
        
except requests.exceptions.ConnectionError:
    print("❌ 连接失败: 后端服务未启动或端口不正确")
except requests.exceptions.Timeout:
    print("❌ 请求超时")
except Exception as e:
    print(f"❌ 错误: {e}")
    import traceback
    traceback.print_exc()

