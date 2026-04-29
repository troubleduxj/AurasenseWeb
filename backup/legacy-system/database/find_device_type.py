#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sys
import psycopg2

sys.stdout.reconfigure(encoding='utf-8')

conn = psycopg2.connect(
    host='127.0.0.1',
    port=5432,
    user='postgres',
    password='Hanatech@123',
    database='devicemonitorV3'
)
cur = conn.cursor()

# 查询使用 Cutter 超级表的设备类型
cur.execute("SELECT type_code, type_name, tdengine_stable_name FROM t_device_type WHERE tdengine_stable_name = 'Cutter'")
row = cur.fetchone()

if row:
    print(f"找到设备类型:")
    print(f"  类型编码: {row[0]}")
    print(f"  类型名称: {row[1]}")
    print(f"  超级表名: {row[2]}")
    print(f"\n请在编辑器中使用类型编码: {row[0]}")
else:
    print("未找到使用 Cutter 超级表的设备类型")
    print("\n可用的设备类型:")
    cur.execute("SELECT type_code, type_name, tdengine_stable_name FROM t_device_type LIMIT 5")
    for r in cur.fetchall():
        print(f"  - {r[0]} ({r[1]}) -> {r[2]}")

conn.close()

