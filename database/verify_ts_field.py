#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""验证 ts 字段是否返回"""
import sys
import requests

sys.stdout.reconfigure(encoding='utf-8')

# 需要先获取 token
token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VyX2lkIjoxLCJ1c2VybmFtZSI6ImFkbWluIiwiaXNfc3VwZXJ1c2VyIjp0cnVlLCJleHAiOjE3NzI1MzAxMDh9.Sf0palELJfVPwnOrbjyQO_kj7-XHaJtC23aFQmI2aag"

url = 'http://localhost:8001/api/v2/tdengine/stable-fields/test_cutter_2'
headers = {
    'Authorization': f'Bearer {token}',
    'token': token
}

try:
    response = requests.get(url, headers=headers, timeout=10)
    
    if response.status_code == 200:
        data = response.json()
        fields = data.get('data', {}).get('fields', [])
        total = data.get('data', {}).get('total', 0)
        
        print(f"✅ API 返回成功")
        print(f"字段总数: {total}")
        
        # 检查是否有 ts 字段
        ts_field = next((f for f in fields if f['field_code'] == 'ts'), None)
        
        if ts_field:
            print(f"\n✅ 找到 ts 字段!")
            print(f"  - field_code: {ts_field['field_code']}")
            print(f"  - field_type: {ts_field['field_type']}")
            print(f"  - field_category: {ts_field['field_category']}")
        else:
            print(f"\n❌ 未找到 ts 字段")
            print(f"\n所有字段:")
            for f in fields:
                print(f"  - {f['field_code']} ({f['field_category']})")
    else:
        print(f"❌ API 返回错误: {response.status_code}")
        print(response.text[:500])
        
except Exception as e:
    print(f"❌ 请求失败: {e}")

