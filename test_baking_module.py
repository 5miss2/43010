#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
烘焙记录模块改进测试脚本
"""

import sys
import os
from datetime import datetime, date, timedelta

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from bakery_management.database import init_db, engine, Base
from bakery_management.services.ingredient_service import IngredientService
from bakery_management.services.recipe_service import RecipeService
from bakery_management.services.production_service import ProductionService
from bakery_management.services.baking_service import BakingService


def test_baking_module():
    """测试烘焙记录模块的所有改进功能"""
    
    print("\n" + "="*70)
    print("        烘焙记录模块改进测试")
    print("="*70)
    
    # 删除旧的数据库文件以确保使用新的表结构
    print("\n【清理旧数据库】")
    try:
        db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 
                               'bakery_management', 'data', 'bakery.db')
        if os.path.exists(db_path):
            os.remove(db_path)
            print("✓ 旧数据库已删除")
        else:
            print("  没有旧数据库")
    except Exception as e:
        print(f"  删除旧数据库失败: {e}")
    
    # 初始化数据库
    print("\n【初始化数据库】")
    try:
        # 确保数据目录存在
        data_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 
                                'bakery_management', 'data')
        if not os.path.exists(data_dir):
            os.makedirs(data_dir)
        
        # 创建新表
        Base.metadata.create_all(bind=engine)
        print("✓ 数据库初始化完成（新表结构）")
    except Exception as e:
        print(f"✗ 数据库初始化失败: {e}")
        return
    
    # 创建服务实例
    ingredient_service = IngredientService()
    recipe_service = RecipeService()
    production_service = ProductionService()
    baking_service = BakingService()
    
    try:
        # ==================== 测试1：创建测试数据 ====================
        print("\n" + "-"*70)
        print("【测试1：创建测试数据】")
        print("-"*70)
        
        # 创建原料
        print("\n1.1 创建原料...")
        try:
            flour = ingredient_service.create_ingredient(
                name="测试面粉",
                unit="千克",
                stock_quantity=100.0,
                unit_price=5.0,
                supplier="测试供应商"
            )
            print(f"  ✓ 创建原料: {flour.name} (ID: {flour.id})")
        except Exception as e:
            print(f"  - 原料已存在或创建失败: {e}")
        
        # 创建配方
        print("\n1.2 创建配方...")
        try:
            ingredients = ingredient_service.get_all_ingredients()
            if ingredients:
                recipe = recipe_service.create_recipe(
                    name="测试蛋糕",
                    description="测试配方",
                    preparation_time=30,
                    baking_time=45
                )
                print(f"  ✓ 创建配方: {recipe.name} (ID: {recipe.id})")
                
                # 向配方添加原料
                recipe_service.add_ingredient_to_recipe(
                    recipe_id=recipe.id,
                    ingredient_id=ingredients[0].id,
                    quantity=0.5
                )
                print(f"  ✓ 向配方添加原料")
        except Exception as e:
            print(f"  - 配方已存在或创建失败: {e}")
        
        # 创建生产计划并开始生产
        print("\n1.3 创建生产计划并开始生产...")
        try:
            recipes = recipe_service.get_all_recipes()
            if recipes:
                plan = production_service.create_production_plan(
                    recipe_id=recipes[0].id,
                    plan_quantity=50,
                    notes="测试生产计划"
                )
                print(f"  ✓ 创建生产计划: {plan.plan_number} (ID: {plan.id})")
                
                # 开始生产
                production_service.start_production(plan.id)
                print(f"  ✓ 开始生产")
        except Exception as e:
            print(f"  - 生产计划创建失败: {e}")
        
        # ==================== 测试2：增强的验证逻辑 ====================
        print("\n" + "-"*70)
        print("【测试2：增强的验证逻辑】")
        print("-"*70)
        
        # 获取生产计划
        in_progress_plans = production_service.get_production_plans_by_status('生产中')
        
        if in_progress_plans:
            plan_id = in_progress_plans[0].id
            
            # 测试无效数量（<=0）
            print("\n2.1 测试无效数量验证（实际数量必须>0）...")
            try:
                baking_service.create_baking_record(
                    production_plan_id=plan_id,
                    actual_quantity=0,  # 无效数量
                    operator="测试员"
                )
                print("  ✗ 验证失败：应该拒绝无效数量")
            except ValueError as e:
                print(f"  ✓ 验证成功: {e}")
            
            # 测试负数数量
            try:
                baking_service.create_baking_record(
                    production_plan_id=plan_id,
                    actual_quantity=-5,  # 无效数量
                    operator="测试员"
                )
                print("  ✗ 验证失败：应该拒绝负数数量")
            except ValueError as e:
                print(f"  ✓ 验证成功: {e}")
            
            # 创建有效的烘焙记录
            print("\n2.2 创建有效的烘焙记录...")
            try:
                record = baking_service.create_baking_record(
                    production_plan_id=plan_id,
                    actual_quantity=50,
                    operator="测试员",
                    notes="测试烘焙记录"
                )
                print(f"  ✓ 烘焙记录创建成功: {record.record_number} (ID: {record.id})")
                print(f"    状态: {record.status}")
                print(f"    实际数量: {record.actual_quantity}")
            except Exception as e:
                print(f"  ✗ 创建失败: {e}")
        
        # ==================== 测试3：状态管理 ====================
        print("\n" + "-"*70)
        print("【测试3：状态管理】")
        print("-"*70)
        
        # 获取进行中的记录
        in_progress_records = baking_service.get_in_progress_records()
        print(f"\n3.1 获取进行中的烘焙记录: {len(in_progress_records)} 条")
        for r in in_progress_records:
            print(f"  - {r.record_number}: 状态={r.status}, 实际数量={r.actual_quantity}")
        
        if in_progress_records:
            record_id = in_progress_records[0].id
            
            # 测试完成烘焙
            print("\n3.2 测试完成烘焙...")
            try:
                completed = baking_service.finish_baking(record_id)
                print(f"  ✓ 烘焙完成: {completed.record_number}")
                print(f"    新状态: {completed.status}")
                print(f"    结束时间: {completed.baking_end_time}")
            except Exception as e:
                print(f"  ✗ 完成失败: {e}")
            
            # 测试重复完成
            print("\n3.3 测试重复完成烘焙（应该失败）...")
            try:
                baking_service.finish_baking(record_id)
                print("  ✗ 验证失败：应该拒绝重复完成")
            except ValueError as e:
                print(f"  ✓ 验证成功: {e}")
            
            # 获取已完成的记录
            completed_records = baking_service.get_completed_records()
            print(f"\n3.4 获取已完成的烘焙记录: {len(completed_records)} 条")
        
        # 测试取消烘焙
        print("\n3.5 创建新记录并测试取消...")
        if in_progress_plans:
            try:
                # 创建新记录
                new_record = baking_service.create_baking_record(
                    production_plan_id=in_progress_plans[0].id,
                    actual_quantity=30,
                    operator="测试员2"
                )
                print(f"  ✓ 创建新记录: {new_record.record_number}")
                
                # 测试取消
                cancelled = baking_service.cancel_baking(
                    new_record.id, 
                    cancel_reason="测试取消"
                )
                print(f"  ✓ 取消成功: {cancelled.record_number}")
                print(f"    新状态: {cancelled.status}")
                
                # 获取已取消的记录
                cancelled_records = baking_service.get_cancelled_records()
                print(f"\n3.6 获取已取消的烘焙记录: {len(cancelled_records)} 条")
            except Exception as e:
                print(f"  ✗ 操作失败: {e}")
        
        # ==================== 测试4：损耗记录增强验证 ====================
        print("\n" + "-"*70)
        print("【测试4：损耗记录增强验证】")
        print("-"*70)
        
        # 获取一个已完成的记录
        completed_records = baking_service.get_completed_records()
        
        if completed_records:
            record_id = completed_records[0].id
            actual_quantity = completed_records[0].actual_quantity
            
            print(f"\n4.1 测试损耗数量验证（实际烘焙数量: {actual_quantity}）...")
            
            # 测试无效损耗数量
            print("\n4.1.1 测试无效损耗数量（<=0）...")
            try:
                baking_service.create_waste_record(
                    baking_record_id=record_id,
                    waste_quantity=0,
                    waste_reason="测试"
                )
                print("  ✗ 验证失败：应该拒绝无效数量")
            except ValueError as e:
                print(f"  ✓ 验证成功: {e}")
            
            # 测试超过实际数量的损耗
            print("\n4.1.2 测试超过实际数量的损耗...")
            try:
                baking_service.create_waste_record(
                    baking_record_id=record_id,
                    waste_quantity=actual_quantity + 10,  # 超过实际数量
                    waste_reason="测试超过"
                )
                print("  ✗ 验证失败：应该拒绝超过实际数量的损耗")
            except ValueError as e:
                print(f"  ✓ 验证成功: {e}")
            
            # 创建有效的损耗记录
            print("\n4.2 创建有效的损耗记录...")
            try:
                waste1 = baking_service.create_waste_record(
                    baking_record_id=record_id,
                    waste_quantity=2,
                    waste_reason="烘焙过度",
                    notes="边缘烤焦"
                )
                print(f"  ✓ 创建损耗记录: {waste1.waste_number}")
                
                waste2 = baking_service.create_waste_record(
                    baking_record_id=record_id,
                    waste_quantity=3,
                    waste_reason="形状不良",
                    notes="脱模失败"
                )
                print(f"  ✓ 创建损耗记录: {waste2.waste_number}")
                
                # 测试累计损耗是否超过
                print("\n4.3 测试累计损耗验证...")
                try:
                    # 尝试创建超过剩余数量的损耗
                    remaining = actual_quantity - 2 - 3
                    baking_service.create_waste_record(
                        baking_record_id=record_id,
                        waste_quantity=remaining + 1,  # 超过剩余
                        waste_reason="测试累计"
                    )
                    print("  ✗ 验证失败：应该拒绝累计超过")
                except ValueError as e:
                    print(f"  ✓ 验证成功: {e}")
                    
            except Exception as e:
                print(f"  ✗ 创建失败: {e}")
        
        # ==================== 测试5：损耗记录更新和删除 ====================
        print("\n" + "-"*70)
        print("【测试5：损耗记录更新和删除】")
        print("-"*70)
        
        # 获取所有损耗记录
        all_wastes = baking_service.get_all_waste_records()
        print(f"\n5.1 获取所有损耗记录: {len(all_wastes)} 条")
        
        if all_wastes:
            waste_id = all_wastes[0].id
            
            # 测试更新损耗记录
            print("\n5.2 测试更新损耗记录...")
            try:
                updated = baking_service.update_waste_record(
                    waste_id,
                    waste_quantity=5,
                    waste_reason="更新后的原因",
                    notes="已更新"
                )
                if updated:
                    print(f"  ✓ 更新成功: 数量={updated.waste_quantity}, 原因={updated.waste_reason}")
            except Exception as e:
                print(f"  ✗ 更新失败: {e}")
            
            # 测试按原因查询
            print("\n5.3 测试按原因查询损耗记录...")
            try:
                results = baking_service.get_waste_records_by_reason("过度")
                print(f"  ✓ 找到 {len(results)} 条包含'过度'的记录")
            except Exception as e:
                print(f"  ✗ 查询失败: {e}")
        
        # ==================== 测试6：统计功能 ====================
        print("\n" + "-"*70)
        print("【测试6：统计功能】")
        print("-"*70)
        
        print("\n6.1 获取全部时间的统计...")
        try:
            stats = baking_service.get_baking_statistics()
            print(f"  总烘焙记录数: {stats['summary']['total_records']}")
            print(f"  总烘焙数量: {stats['summary']['total_quantity']}")
            print(f"  总损耗数量: {stats['summary']['total_waste_quantity']}")
            print(f"  损耗率: {stats['summary']['waste_rate']}%")
            print(f"  平均烘焙时长: {stats['summary']['avg_baking_time_minutes']} 分钟")
            print(f"  状态分布:")
            print(f"    进行中: {stats['status_breakdown']['in_progress']}")
            print(f"    已完成: {stats['status_breakdown']['completed']}")
            print(f"    已取消: {stats['status_breakdown']['cancelled']}")
            
            if stats['waste_by_reason']:
                print(f"  损耗原因统计:")
                for reason, data in stats['waste_by_reason'].items():
                    print(f"    {reason}: {data['count']}次, 数量: {data['quantity']}")
        except Exception as e:
            print(f"  ✗ 统计失败: {e}")
        
        # ==================== 测试7：烘焙记录详情 ====================
        print("\n" + "-"*70)
        print("【测试7：烘焙记录详情】")
        print("-"*70)
        
        completed_records = baking_service.get_completed_records()
        if completed_records:
            record_id = completed_records[0].id
            
            print(f"\n7.1 获取烘焙记录详情 (ID: {record_id})...")
            try:
                detail = baking_service.get_baking_record_detail(record_id)
                if detail:
                    print(f"  ✓ 获取成功:")
                    print(f"    记录号: {detail['record_number']}")
                    print(f"    状态: {detail['status']}")
                    print(f"    实际烘焙数量: {detail['actual_quantity']}")
                    print(f"    总损耗数量: {detail['total_waste']}")
                    print(f"    损耗率: {detail['waste_rate']}%")
                    print(f"    已入库数量: {detail['total_finished']}")
                    print(f"    可用数量: {detail['available_quantity']}")
                    
                    if detail['waste_records']:
                        print(f"    损耗记录数: {len(detail['waste_records'])}")
            except Exception as e:
                print(f"  ✗ 获取失败: {e}")
        
        # ==================== 测试8：删除功能 ====================
        print("\n" + "-"*70)
        print("【测试8：删除功能】")
        print("-"*70)
        
        # 测试删除损耗记录
        all_wastes = baking_service.get_all_waste_records()
        if all_wastes:
            waste_id = all_wastes[-1].id  # 获取最后一个
            
            print(f"\n8.1 测试删除损耗记录 (ID: {waste_id})...")
            try:
                success, message = baking_service.delete_waste_record(waste_id)
                if success:
                    print(f"  ✓ 删除成功: {message}")
                else:
                    print(f"  ✗ 删除失败: {message}")
            except Exception as e:
                print(f"  ✗ 删除失败: {e}")
        
        # 测试删除烘焙记录（有关联数据的情况）
        completed_records = baking_service.get_completed_records()
        if completed_records:
            record_id = completed_records[0].id
            
            print(f"\n8.2 测试删除烘焙记录（有关联数据）(ID: {record_id})...")
            try:
                # 先尝试非强制删除
                success, message = baking_service.delete_baking_record(record_id, force=False)
                if not success:
                    print(f"  ✓ 非强制删除被拒绝（正确行为）: {message}")
                
                # 强制删除
                print(f"\n8.3 测试强制删除烘焙记录 (ID: {record_id})...")
                success, message = baking_service.delete_baking_record(record_id, force=True)
                if success:
                    print(f"  ✓ 强制删除成功: {message}")
                else:
                    print(f"  ✗ 删除失败: {message}")
            except Exception as e:
                print(f"  ✗ 操作失败: {e}")
        
    except Exception as e:
        print(f"\n测试过程中发生错误: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        # 关闭服务
        ingredient_service.close()
        recipe_service.close()
        production_service.close()
        baking_service.close()
        
        print("\n" + "="*70)
        print("        测试完成！")
        print("="*70)
        
        print("\n【功能改进总结】")
        print("  ✓ 状态管理：进行中、已完成、已取消")
        print("  ✓ 增强验证：数量必须>0，损耗不能超过实际数量")
        print("  ✓ 取消烘焙功能")
        print("  ✓ 按状态查询烘焙记录")
        print("  ✓ 损耗记录更新和删除")
        print("  ✓ 按原因查询损耗记录")
        print("  ✓ 烘焙统计功能（总数量、损耗率、平均时长等）")
        print("  ✓ 烘焙记录详情（包含关联数据）")
        print("  ✓ 级联删除功能")


if __name__ == "__main__":
    test_baking_module()
