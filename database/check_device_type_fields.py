#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""检查 t_device_type 表字段"""

import sys
import psycopg2

sys.stdout.reconfigure(encoding='utf-8')

try:
    conn = psycopg2.connect(
        host='127.0.0.1',
        port=5432,
        user='postgres',
        password='Hanatech@123',
        database='devicemonitorV3'
    )
    cur = conn.cursor()
    
    # 查询表字段
    cur.execute("""
        SELECT column_name, data_type, is_nullable
        FROM information_schema.columns 
        WHERE table_name = 't_device_type' 
        ORDER BY ordinal_position
    """)
    
    print("=" * 60)
    print("t_device_type 表字段列表:")
    print("=" * 60)
    
    fields = cur.fetchall()
    for field in fields:
        print(f"字段名: {field[0]:<30} 类型: {field[1]:<20} 可空: {field[2]}")
    
    print("\n" + "=" * 60)
    print(f"总共 {len(fields)} 个字段")
    print("=" * 60)
    
    # 检查是否有 device_model 字段
    field_names = [f[0] for f in fields]
    if 'device_model' in field_names:
        print("\n✅ device_model 字段存在")
    else:
        print("\n❌ device_model 字段不存在")
        print("需要添加该字段到数据库表中")
    
    cur.close()
    conn.close()
    
except Exception as e:
    print(f"错误: {e}")
    sys.exit(1)

