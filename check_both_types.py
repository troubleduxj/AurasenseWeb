import asyncio
import asyncpg

async def check_welding_fields():
    conn = await asyncpg.connect(
        host='localhost',
        port=5432,
        user='postgres',
        password='Aa112211',
        database='hlzg_v3'
    )
    
    print('=' * 80)
    print('焊机(welding)字段配置:')
    print('=' * 80)
    rows = await conn.fetch('''
        SELECT field_code, field_name, is_monitoring_key, is_card_visible, card_display_order
        FROM t_device_field
        WHERE device_type_code = 'welding'
        ORDER BY card_display_order, field_code
    ''')
    
    print(f"{'字段代码':<20} {'字段名称':<15} {'监测':<8} {'卡片显示':<10} {'显示顺序':<10}")
    print('-' * 80)
    for row in rows:
        print(f"{row['field_code']:<20} {row['field_name']:<15} {str(row['is_monitoring_key']):<8} {str(row['is_card_visible']):<10} {row['card_display_order']:<10}")
    
    print('\n' + '=' * 80)
    print('切割机(cutter)字段配置:')
    print('=' * 80)
    rows2 = await conn.fetch('''
        SELECT field_code, field_name, is_monitoring_key, is_card_visible, card_display_order
        FROM t_device_field
        WHERE device_type_code = 'cutter'
        ORDER BY card_display_order, field_code
    ''')
    
    print(f"{'字段代码':<20} {'字段名称':<15} {'监测':<8} {'卡片显示':<10} {'显示顺序':<10}")
    print('-' * 80)
    for row in rows2:
        print(f"{row['field_code']:<20} {row['field_name']:<15} {str(row['is_monitoring_key']):<8} {str(row['is_card_visible']):<10} {row['card_display_order']:<10}")
    
    await conn.close()

asyncio.run(check_welding_fields())

