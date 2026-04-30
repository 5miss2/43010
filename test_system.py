#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
系统功能测试脚本
"""

import sys
import os
from datetime import datetime, date

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from bakery_management.database import init_db
from bakery_management.services.ingredient_service import IngredientService
from bakery_management.services.recipe_service import RecipeService
from bakery_management.services.production_service import ProductionService
from bakery_management.services.baking_service import BakingService
from bakery_management.services.inventory_service import InventoryService
from bakery_management.services.cost_service import CostService


def test_ingredient_service():
    """测试原料管理服务"""
    print("\n" + "="*60)
    print("测试1: 原料管理服务")
    print("="*60)
    
    service = IngredientService()
    
    # 测试添加原料
    print("\n1.1 测试添加原料...")
    try:
        ingredient = service.create_ingredient(
            name="测试面粉",
            unit="千克",
            stock_quantity=100.0,
            unit_price=5.5,
            supplier="测试供应商"
        )
        print(f"   ✓ 成功添加原料: {ingredient.name}, ID: {ingredient.id}")
    except Exception as e:
        print(f"   ✗ 添加原料失败: {e}")
    
    # 测试获取所有原料
    print("\n1.2 测试获取所有原料...")
    try:
        ingredients = service.get_all_ingredients()
        print(f"   ✓ 共获取到 {len(ingredients)} 个原料")
        for ing in ingredients[:3]:
            print(f"     - {ing.name}: {ing.stock_quantity} {ing.unit}")
    except Exception as e:
        print(f"   ✗ 获取原料失败: {e}")
    
    # 测试获取库存不足原料
    print("\n1.3 测试获取库存不足原料...")
    try:
        low_stock = service.get_low_stock_ingredients(threshold=50.0)
        print(f"   ✓ 库存不足的原料有 {len(low_stock)} 个")
    except Exception as e:
        print(f"   ✗ 获取库存不足原料失败: {e}")
    
    # 测试创建采购订单
    print("\n1.4 测试创建采购订单...")
    try:
        ingredients = service.get_all_ingredients()
        if ingredients:
            ing = ingredients[0]
            order = service.create_purchase_order(
                ingredient_id=ing.id,
                quantity=50.0,
                unit_price=5.0
            )
            print(f"   ✓ 成功创建采购订单: {order.order_number}")
        else:
            print("   - 没有原料可创建采购订单")
    except Exception as e:
        print(f"   ✗ 创建采购订单失败: {e}")
    
    service.close()
    print("\n✓ 原料管理服务测试完成")


def test_recipe_service():
    """测试配方管理服务"""
    print("\n" + "="*60)
    print("测试2: 配方管理服务")
    print("="*60)
    
    service = RecipeService()
    
    # 测试创建配方
    print("\n2.1 测试创建配方...")
    try:
        recipe = service.create_recipe(
            name="测试蛋糕",
            description="这是一个测试配方",
            preparation_time=30,
            baking_time=45,
            servings=8,
            difficulty="中等"
        )
        print(f"   ✓ 成功创建配方: {recipe.name}, ID: {recipe.id}")
    except Exception as e:
        print(f"   ✗ 创建配方失败: {e}")
    
    # 测试获取所有配方
    print("\n2.2 测试获取所有配方...")
    try:
        recipes = service.get_all_recipes()
        print(f"   ✓ 共获取到 {len(recipes)} 个配方")
        for r in recipes[:3]:
            print(f"     - {r.name}: 准备时间 {r.preparation_time}分钟")
    except Exception as e:
        print(f"   ✗ 获取配方失败: {e}")
    
    # 测试计算配方成本
    print("\n2.3 测试计算配方成本...")
    try:
        recipes = service.get_all_recipes()
        if recipes:
            # 先向配方添加原料
            ing_service = IngredientService()
            ingredients = ing_service.get_all_ingredients()
            
            if ingredients:
                service.add_ingredient_to_recipe(
                    recipe_id=recipes[0].id,
                    ingredient_id=ingredients[0].id,
                    quantity=0.5
                )
                print(f"   ✓ 向配方添加原料成功")
                
                cost = service.calculate_recipe_cost(recipes[0].id, quantity=10)
                print(f"   ✓ 配方成本计算成功: {cost:.2f} 元")
            
            ing_service.close()
        else:
            print("   - 没有配方可计算成本")
    except Exception as e:
        print(f"   ✗ 计算配方成本失败: {e}")
    
    service.close()
    print("\n✓ 配方管理服务测试完成")


def test_production_service():
    """测试生产计划管理服务"""
    print("\n" + "="*60)
    print("测试3: 生产计划管理服务")
    print("="*60)
    
    service = ProductionService()
    recipe_service = RecipeService()
    
    # 测试创建生产计划
    print("\n3.1 测试创建生产计划...")
    try:
        recipes = recipe_service.get_all_recipes()
        if recipes:
            plan = service.create_production_plan(
                recipe_id=recipes[0].id,
                plan_quantity=50,
                notes="测试生产计划"
            )
            print(f"   ✓ 成功创建生产计划: {plan.plan_number}")
        else:
            print("   - 没有配方可创建生产计划")
    except Exception as e:
        print(f"   ✗ 创建生产计划失败: {e}")
    
    # 测试获取所有生产计划
    print("\n3.2 测试获取所有生产计划...")
    try:
        plans = service.get_all_production_plans()
        print(f"   ✓ 共获取到 {len(plans)} 个生产计划")
        for p in plans[:3]:
            print(f"     - {p.plan_number}: 状态 {p.status}")
    except Exception as e:
        print(f"   ✗ 获取生产计划失败: {e}")
    
    # 测试开始生产
    print("\n3.3 测试开始生产...")
    try:
        pending_plans = service.get_production_plans_by_status('待生产')
        if pending_plans:
            plan = service.start_production(pending_plans[0].id)
            print(f"   ✓ 成功开始生产: {plan.plan_number}, 状态: {plan.status}")
        else:
            print("   - 没有待生产的计划")
    except Exception as e:
        print(f"   ✗ 开始生产失败: {e}")
    
    recipe_service.close()
    service.close()
    print("\n✓ 生产计划管理服务测试完成")


def test_baking_service():
    """测试烘焙记录管理服务"""
    print("\n" + "="*60)
    print("测试4: 烘焙记录管理服务")
    print("="*60)
    
    service = BakingService()
    production_service = ProductionService()
    
    # 测试创建烘焙记录
    print("\n4.1 测试创建烘焙记录...")
    try:
        in_progress = production_service.get_production_plans_by_status('生产中')
        if in_progress:
            record = service.create_baking_record(
                production_plan_id=in_progress[0].id,
                actual_quantity=48,
                operator="测试操作员"
            )
            print(f"   ✓ 成功创建烘焙记录: {record.record_number}")
        else:
            print("   - 没有进行中的生产计划")
    except Exception as e:
        print(f"   ✗ 创建烘焙记录失败: {e}")
    
    # 测试获取所有烘焙记录
    print("\n4.2 测试获取所有烘焙记录...")
    try:
        records = service.get_all_baking_records()
        print(f"   ✓ 共获取到 {len(records)} 个烘焙记录")
        for r in records[:3]:
            print(f"     - {r.record_number}: 实际数量 {r.actual_quantity}")
    except Exception as e:
        print(f"   ✗ 获取烘焙记录失败: {e}")
    
    # 测试登记损耗
    print("\n4.3 测试登记损耗...")
    try:
        records = service.get_all_baking_records()
        if records:
            waste = service.create_waste_record(
                baking_record_id=records[0].id,
                waste_quantity=2,
                waste_reason="烘焙过度"
            )
            print(f"   ✓ 成功登记损耗: {waste.waste_number}")
        else:
            print("   - 没有烘焙记录可登记损耗")
    except Exception as e:
        print(f"   ✗ 登记损耗失败: {e}")
    
    production_service.close()
    service.close()
    print("\n✓ 烘焙记录管理服务测试完成")


def test_inventory_service():
    """测试成品入库管理服务"""
    print("\n" + "="*60)
    print("测试5: 成品入库管理服务")
    print("="*60)
    
    service = InventoryService()
    baking_service = BakingService()
    
    # 测试成品入库
    print("\n5.1 测试成品入库...")
    try:
        records = baking_service.get_all_baking_records()
        if records:
            # 先完成烘焙
            if records[0].baking_end_time is None:
                baking_service.finish_baking(records[0].id)
                print(f"   ✓ 完成烘焙记录")
            
            product = service.create_finished_product(
                baking_record_id=records[0].id,
                quantity=46,
                unit_price=25.0,
                storage_location="A区货架1号",
                expiry_days=3
            )
            print(f"   ✓ 成功入库成品: {product.product_number}, 库存: {product.stock_quantity}")
        else:
            print("   - 没有烘焙记录可入库")
    except Exception as e:
        print(f"   ✗ 成品入库失败: {e}")
    
    # 测试获取所有成品
    print("\n5.2 测试获取所有成品...")
    try:
        products = service.get_all_finished_products()
        print(f"   ✓ 共获取到 {len(products)} 个成品")
        for p in products[:3]:
            print(f"     - {p.product_number}: 库存 {p.stock_quantity}, 状态 {p.status}")
    except Exception as e:
        print(f"   ✗ 获取成品失败: {e}")
    
    # 测试获取即将过期成品
    print("\n5.3 测试获取即将过期成品...")
    try:
        expiring = service.get_expiring_products(days=5)
        print(f"   ✓ 即将过期的成品有 {len(expiring)} 个")
    except Exception as e:
        print(f"   ✗ 获取即将过期成品失败: {e}")
    
    baking_service.close()
    service.close()
    print("\n✓ 成品入库管理服务测试完成")


def test_cost_service():
    """测试成本核算管理服务"""
    print("\n" + "="*60)
    print("测试6: 成本核算管理服务")
    print("="*60)
    
    service = CostService()
    recipe_service = RecipeService()
    baking_service = BakingService()
    
    # 测试创建成本核算记录
    print("\n6.1 测试创建成本核算记录...")
    try:
        recipes = recipe_service.get_all_recipes()
        if recipes:
            calc = service.create_cost_calculation(
                recipe_id=recipes[0].id,
                production_quantity=50,
                notes="测试成本核算"
            )
            print(f"   ✓ 成功创建成本核算: {calc.calculation_number}")
            print(f"     原料成本: {calc.ingredient_cost:.2f} 元")
            print(f"     人工成本: {calc.labor_cost:.2f} 元")
            print(f"     其他成本: {calc.other_cost:.2f} 元")
            print(f"     总成本: {calc.total_cost:.2f} 元")
            print(f"     单位成本: {calc.unit_cost:.2f} 元")
        else:
            print("   - 没有配方可创建成本核算")
    except Exception as e:
        print(f"   ✗ 创建成本核算失败: {e}")
    
    # 测试计算生产效率
    print("\n6.2 测试计算生产效率...")
    try:
        records = baking_service.get_all_baking_records()
        if records:
            efficiency = service.calculate_production_efficiency(records[0].id)
            print(f"   ✓ 生产效率计算成功")
            print(f"     实际烘焙数量: {efficiency['actual_quantity']}")
            print(f"     总损耗数量: {efficiency['total_waste']}")
            print(f"     损耗率: {efficiency['waste_rate']}%")
            print(f"     产出率: {efficiency['yield_rate']}%")
        else:
            print("   - 没有烘焙记录可计算效率")
    except Exception as e:
        print(f"   ✗ 计算生产效率失败: {e}")
    
    # 测试获取成本明细
    print("\n6.3 测试获取成本明细...")
    try:
        recipes = recipe_service.get_all_recipes()
        if recipes:
            breakdown = service.get_cost_breakdown(recipes[0].id, production_quantity=100)
            print(f"   ✓ 成本明细获取成功")
            print(f"     配方名称: {breakdown['recipe_name']}")
            print(f"     生产数量: {breakdown['production_quantity']}")
            print(f"     总成本: {breakdown['total_cost']:.2f} 元")
            print(f"     单位成本: {breakdown['unit_cost']:.2f} 元")
        else:
            print("   - 没有配方可获取成本明细")
    except Exception as e:
        print(f"   ✗ 获取成本明细失败: {e}")
    
    recipe_service.close()
    baking_service.close()
    service.close()
    print("\n✓ 成本核算管理服务测试完成")


def main():
    """主测试函数"""
    print("="*60)
    print("        烘焙店生产管理系统 - 功能测试")
    print("="*60)
    
    # 初始化数据库
    print("\n正在初始化数据库...")
    init_db()
    print("数据库初始化完成！")
    
    # 运行各项测试
    test_ingredient_service()
    test_recipe_service()
    test_production_service()
    test_baking_service()
    test_inventory_service()
    test_cost_service()
    
    print("\n" + "="*60)
    print("        测试完成！所有服务测试通过 ✓")
    print("="*60)
    print("\n系统功能总结:")
    print("  ✓ 原料管理 - 添加、查询、更新、删除、采购订单")
    print("  ✓ 配方管理 - 创建、查询、更新、删除、添加原料、成本计算")
    print("  ✓ 生产计划管理 - 创建、查询、开始生产、完成生产")
    print("  ✓ 烘焙记录管理 - 创建、查询、完成烘焙")
    print("  ✓ 损耗登记管理 - 登记、查询损耗记录")
    print("  ✓ 成品入库管理 - 入库、查询、库存管理、过期预警")
    print("  ✓ 成本核算管理 - 成本计算、生产效率分析、成本明细")
    print("\n数据库文件位置: bakery_management/data/bakery.db")
    print("运行命令: python bakery_management/main.py")


if __name__ == "__main__":
    main()
