#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sys
import requests

sys.stdout.reconfigure(encoding='utf-8')

try:
    url = 'http://localhost:8001/api/v2/tdengine/stable-fields/Cutter'
    print(f"测试 API: {url}")
    
    response = requests.get(url, timeout=10)
    
    print(f"状态码: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print("响应成功!")
        print(f"字段数量: {data.get('data', {}).get('total', 0)}")
        
        fields = data.get('data', {}).get('fields', [])
        print(f"\n前3个字段:")
        for i, field in enumerate(fields[:3]):
            print(f"  {i+1}. {field.get('field_code')} - {field.get('field_category')} - {field.get('field_type')}")
    else:
        print("响应失败!")
        try:
            error_data = response.json()
            print(f"错误信息: {error_data.get('message', '未知错误')}")
        except:
            print(f"错误内容: {response.text[:500]}")
            
except Exception as e:
    print(f"请求失败: {e}")
    import traceback
    traceback.print_exc()

