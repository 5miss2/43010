#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
烘焙店生产管理系统 - 主入口
"""

import sys
import os
from datetime import datetime, date

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from bakery_management.database import init_db
from bakery_management.services.ingredient_service import IngredientService
from bakery_management.services.recipe_service import RecipeService
from bakery_management.services.production_service import ProductionService
from bakery_management.services.baking_service import BakingService
from bakery_management.services.inventory_service import InventoryService
from bakery_management.services.cost_service import CostService


class BakeryManagementSystem:
    """烘焙店生产管理系统主类"""
    
    def __init__(self):
        self.ingredient_service = IngredientService()
        self.recipe_service = RecipeService()
        self.production_service = ProductionService()
        self.baking_service = BakingService()
        self.inventory_service = InventoryService()
        self.cost_service = CostService()
    
    def close(self):
        """关闭所有服务"""
        self.ingredient_service.close()
        self.recipe_service.close()
        self.production_service.close()
        self.baking_service.close()
        self.inventory_service.close()
        self.cost_service.close()
    
    def display_menu(self):
        """显示主菜单"""
        print("\n" + "="*60)
        print("            烘焙店生产管理系统 v1.0.0")
        print("="*60)
        print("\n【主菜单】")
        print("-"*40)
        print("1. 原料管理")
        print("2. 配方管理")
        print("3. 生产计划管理")
        print("4. 烘焙记录管理")
        print("5. 损耗登记管理")
        print("6. 成品入库管理")
        print("7. 成本核算管理")
        print("8. 初始化测试数据")
        print("0. 退出系统")
        print("-"*40)
    
    def display_ingredient_menu(self):
        """显示原料管理菜单"""
        print("\n【原料管理】")
        print("-"*40)
        print("1. 添加原料")
        print("2. 查看所有原料")
        print("3. 查看库存不足原料")
        print("4. 更新原料信息")
        print("5. 删除原料")
        print("6. 创建采购订单")
        print("7. 查看所有采购订单")
        print("8. 入库采购订单")
        print("0. 返回主菜单")
        print("-"*40)
    
    def display_recipe_menu(self):
        """显示配方管理菜单"""
        print("\n【配方管理】")
        print("-"*40)
        print("1. 创建配方")
        print("2. 查看所有配方")
        print("3. 查看配方详情（含原料）")
        print("4. 向配方添加原料")
        print("5. 更新配方信息")
        print("6. 删除配方")
        print("7. 计算配方成本")
        print("0. 返回主菜单")
        print("-"*40)
    
    def display_production_menu(self):
        """显示生产计划管理菜单"""
        print("\n【生产计划管理】")
        print("-"*40)
        print("1. 创建生产计划")
        print("2. 查看所有生产计划")
        print("3. 查看待生产计划")
        print("4. 开始生产")
        print("5. 完成生产")
        print("6. 更新生产计划")
        print("7. 删除生产计划")
        print("0. 返回主菜单")
        print("-"*40)
    
    def display_baking_menu(self):
        """显示烘焙记录管理菜单"""
        print("\n【烘焙记录管理】")
        print("-"*40)
        print("1. 创建烘焙记录")
        print("2. 查看所有烘焙记录")
        print("3. 查看进行中的烘焙记录")
        print("4. 查看已完成的烘焙记录")
        print("5. 查看烘焙记录详情")
        print("6. 完成烘焙")
        print("7. 取消烘焙")
        print("8. 更新烘焙记录")
        print("9. 删除烘焙记录")
        print("10. 查看烘焙统计")
        print("0. 返回主菜单")
        print("-"*40)
    
    def display_waste_menu(self):
        """显示损耗登记管理菜单"""
        print("\n【损耗登记管理】")
        print("-"*40)
        print("1. 登记损耗")
        print("2. 查看所有损耗记录")
        print("3. 查看某烘焙记录的损耗")
        print("4. 按原因查询损耗记录")
        print("5. 更新损耗记录")
        print("6. 删除损耗记录")
        print("0. 返回主菜单")
        print("-"*40)
    
    def display_inventory_menu(self):
        """显示成品入库管理菜单"""
        print("\n【成品入库管理】")
        print("-"*40)
        print("1. 成品入库")
        print("2. 查看所有成品")
        print("3. 查看即将过期成品")
        print("4. 查看已过期成品")
        print("5. 更新库存（销售/退货）")
        print("6. 标记为过期")
        print("0. 返回主菜单")
        print("-"*40)
    
    def display_cost_menu(self):
        """显示成本核算管理菜单"""
        print("\n【成本核算管理】")
        print("-"*40)
        print("1. 创建成本核算记录")
        print("2. 查看所有成本核算记录")
        print("3. 查看某配方的成本核算")
        print("4. 计算生产效率")
        print("5. 查看成本明细")
        print("0. 返回主菜单")
        print("-"*40)
    
    def get_input(self, prompt, default=None, input_type=str):
        """获取用户输入"""
        while True:
            try:
                user_input = input(prompt).strip()
                if not user_input and default is not None:
                    return default
                if input_type == int:
                    return int(user_input)
                elif input_type == float:
                    return float(user_input)
                elif input_type == date:
                    return datetime.strptime(user_input, '%Y-%m-%d').date()
                return user_input
            except ValueError:
                print(f"输入无效，请重新输入（预期类型: {input_type.__name__}）")
    
    def ingredient_management(self):
        """原料管理功能"""
        while True:
            self.display_ingredient_menu()
            choice = self.get_input("请选择操作: ", input_type=int)
            
            if choice == 0:
                break
            
            elif choice == 1:
                # 添加原料
                name = self.get_input("请输入原料名称: ")
                unit = self.get_input("请输入单位（如克、千克、毫升）: ")
                stock_quantity = self.get_input("请输入初始库存数量（默认0）: ", default=0, input_type=float)
                unit_price = self.get_input("请输入单价（默认0）: ", default=0, input_type=float)
                supplier = self.get_input("请输入供应商（可选）: ", default="")
                
                try:
                    ingredient = self.ingredient_service.create_ingredient(
                        name=name,
                        unit=unit,
                        stock_quantity=stock_quantity,
                        unit_price=unit_price,
                        supplier=supplier if supplier else None
                    )
                    print(f"\n原料添加成功！ID: {ingredient.id}, 名称: {ingredient.name}")
                except Exception as e:
                    print(f"添加失败: {e}")
            
            elif choice == 2:
                # 查看所有原料
                ingredients = self.ingredient_service.get_all_ingredients()
                if not ingredients:
                    print("\n暂无原料记录")
                else:
                    print(f"\n{'ID':<5}{'名称':<20}{'单位':<10}{'库存数量':<12}{'单价':<10}{'供应商':<20}")
                    print("-"*80)
                    for ing in ingredients:
                        print(f"{ing.id:<5}{ing.name:<20}{ing.unit:<10}{ing.stock_quantity:<12}{ing.unit_price:<10}{ing.supplier or '-':<20}")
            
            elif choice == 3:
                # 查看库存不足原料
                threshold = self.get_input("请输入库存预警阈值（默认10）: ", default=10, input_type=float)
                ingredients = self.ingredient_service.get_low_stock_ingredients(threshold)
                if not ingredients:
                    print(f"\n库存充足，没有库存低于 {threshold} 的原料")
                else:
                    print(f"\n库存不足的原料（阈值: {threshold}）:")
                    print(f"{'ID':<5}{'名称':<20}{'单位':<10}{'库存数量':<12}{'单价':<10}")
                    print("-"*60)
                    for ing in ingredients:
                        print(f"{ing.id:<5}{ing.name:<20}{ing.unit:<10}{ing.stock_quantity:<12}{ing.unit_price:<10}")
            
            elif choice == 4:
                # 更新原料信息
                ingredient_id = self.get_input("请输入要更新的原料ID: ", input_type=int)
                ingredient = self.ingredient_service.get_ingredient_by_id(ingredient_id)
                if not ingredient:
                    print(f"\n原料ID {ingredient_id} 不存在")
                    continue
                
                print(f"\n当前信息: 名称={ingredient.name}, 单位={ingredient.unit}, 库存={ingredient.stock_quantity}, 单价={ingredient.unit_price}")
                print("（直接回车保持原值）")
                
                name = self.get_input(f"新名称 [{ingredient.name}]: ", default=ingredient.name)
                unit = self.get_input(f"新单位 [{ingredient.unit}]: ", default=ingredient.unit)
                stock_quantity = self.get_input(f"新库存数量 [{ingredient.stock_quantity}]: ", default=ingredient.stock_quantity, input_type=float)
                unit_price = self.get_input(f"新单价 [{ingredient.unit_price}]: ", default=ingredient.unit_price, input_type=float)
                
                try:
                    updated = self.ingredient_service.update_ingredient(
                        ingredient_id,
                        name=name,
                        unit=unit,
                        stock_quantity=stock_quantity,
                        unit_price=unit_price
                    )
                    print(f"\n原料更新成功！")
                except Exception as e:
                    print(f"更新失败: {e}")
            
            elif choice == 5:
                # 删除原料
                ingredient_id = self.get_input("请输入要删除的原料ID: ", input_type=int)
                confirm = self.get_input(f"确认删除原料ID {ingredient_id}? (y/n): ")
                if confirm.lower() == 'y':
                    try:
                        if self.ingredient_service.delete_ingredient(ingredient_id):
                            print(f"\n原料删除成功！")
                        else:
                            print(f"\n原料ID {ingredient_id} 不存在")
                    except Exception as e:
                        print(f"删除失败: {e}")
            
            elif choice == 6:
                # 创建采购订单
                ingredients = self.ingredient_service.get_all_ingredients()
                if not ingredients:
                    print("\n暂无原料，请先添加原料")
                    continue
                
                print(f"\n可用原料:")
                print(f"{'ID':<5}{'名称':<20}{'单位':<10}{'当前库存':<12}{'单价':<10}")
                print("-"*60)
                for ing in ingredients:
                    print(f"{ing.id:<5}{ing.name:<20}{ing.unit:<10}{ing.stock_quantity:<12}{ing.unit_price:<10}")
                
                ingredient_id = self.get_input("请输入原料ID: ", input_type=int)
                quantity = self.get_input("请输入采购数量: ", input_type=float)
                unit_price = self.get_input("请输入采购单价: ", input_type=float)
                
                try:
                    purchase_order = self.ingredient_service.create_purchase_order(
                        ingredient_id=ingredient_id,
                        quantity=quantity,
                        unit_price=unit_price
                    )
                    print(f"\n采购订单创建成功！订单号: {purchase_order.order_number}")
                except Exception as e:
                    print(f"创建失败: {e}")
            
            elif choice == 7:
                # 查看所有采购订单
                orders = self.ingredient_service.get_all_purchase_orders()
                if not orders:
                    print("\n暂无采购订单")
                else:
                    print(f"\n{'订单号':<15}{'原料ID':<10}{'数量':<10}{'单价':<10}{'总价':<10}{'状态':<10}{'采购日期':<12}")
                    print("-"*80)
                    for order in orders:
                        print(f"{order.order_number:<15}{order.ingredient_id:<10}{order.quantity:<10}{order.unit_price:<10}{order.total_price:<10}{order.status:<10}{str(order.purchase_date):<12}")
            
            elif choice == 8:
                # 入库采购订单
                pending_orders = self.ingredient_service.get_purchase_orders_by_status('待入库')
                if not pending_orders:
                    print("\n没有待入库的采购订单")
                    continue
                
                print(f"\n待入库订单:")
                print(f"{'ID':<5}{'订单号':<15}{'原料ID':<10}{'数量':<10}{'总价':<10}")
                print("-"*55)
                for order in pending_orders:
                    print(f"{order.id:<5}{order.order_number:<15}{order.ingredient_id:<10}{order.quantity:<10}{order.total_price:<10}")
                
                order_id = self.get_input("请输入要入库的订单ID: ", input_type=int)
                try:
                    order = self.ingredient_service.receive_purchase_order(order_id)
                    if order:
                        print(f"\n入库成功！订单 {order.order_number} 状态已更新为'已入库'")
                        print(f"原料库存已增加 {order.quantity}")
                    else:
                        print(f"\n订单ID {order_id} 不存在")
                except Exception as e:
                    print(f"入库失败: {e}")
            
            else:
                print("\n无效选项，请重新选择")
    
    def recipe_management(self):
        """配方管理功能"""
        while True:
            self.display_recipe_menu()
            choice = self.get_input("请选择操作: ", input_type=int)
            
            if choice == 0:
                break
            
            elif choice == 1:
                # 创建配方
                name = self.get_input("请输入配方名称: ")
                description = self.get_input("请输入配方描述（可选）: ", default="")
                preparation_time = self.get_input("请输入准备时间（分钟，默认0）: ", default=0, input_type=int)
                baking_time = self.get_input("请输入烘焙时间（分钟，默认0）: ", default=0, input_type=int)
                servings = self.get_input("请输入份数（默认1）: ", default=1, input_type=int)
                difficulty = self.get_input("请输入难度（简单/中等/困难，默认中等）: ", default="中等")
                instructions = self.get_input("请输入制作步骤（可选）: ", default="")
                
                try:
                    recipe = self.recipe_service.create_recipe(
                        name=name,
                        description=description if description else None,
                        preparation_time=preparation_time,
                        baking_time=baking_time,
                        servings=servings,
                        difficulty=difficulty,
                        instructions=instructions if instructions else None
                    )
                    print(f"\n配方创建成功！ID: {recipe.id}, 名称: {recipe.name}")
                except Exception as e:
                    print(f"创建失败: {e}")
            
            elif choice == 2:
                # 查看所有配方
                recipes = self.recipe_service.get_all_recipes()
                if not recipes:
                    print("\n暂无配方记录")
                else:
                    print(f"\n{'ID':<5}{'名称':<20}{'准备时间':<10}{'烘焙时间':<10}{'份数':<8}{'难度':<10}")
                    print("-"*65)
                    for recipe in recipes:
                        print(f"{recipe.id:<5}{recipe.name:<20}{recipe.preparation_time:<10}{recipe.baking_time:<10}{recipe.servings:<8}{recipe.difficulty:<10}")
            
            elif choice == 3:
                # 查看配方详情
                recipe_id = self.get_input("请输入配方ID: ", input_type=int)
                recipe = self.recipe_service.get_recipe_by_id(recipe_id)
                if not recipe:
                    print(f"\n配方ID {recipe_id} 不存在")
                    continue
                
                print(f"\n{'='*50}")
                print(f"配方名称: {recipe.name}")
                print(f"{'='*50}")
                print(f"描述: {recipe.description or '-'}")
                print(f"准备时间: {recipe.preparation_time} 分钟")
                print(f"烘焙时间: {recipe.baking_time} 分钟")
                print(f"份数: {recipe.servings}")
                print(f"难度: {recipe.difficulty}")
                print(f"制作步骤: {recipe.instructions or '-'}")
                
                if recipe.recipe_ingredients:
                    print(f"\n配方原料:")
                    print(f"{'原料ID':<10}{'原料名称':<20}{'用量':<15}{'单位':<10}{'单价':<10}")
                    print("-"*65)
                    for ri in recipe.recipe_ingredients:
                        ing = ri.ingredient
                        print(f"{ing.id:<10}{ing.name:<20}{ri.quantity:<15}{ing.unit:<10}{ing.unit_price:<10}")
                else:
                    print("\n该配方暂无原料")
            
            elif choice == 4:
                # 向配方添加原料
                recipes = self.recipe_service.get_all_recipes()
                ingredients = self.ingredient_service.get_all_ingredients()
                
                if not recipes or not ingredients:
                    print("\n请先创建配方和添加原料")
                    continue
                
                print(f"\n可用配方:")
                for r in recipes:
                    print(f"  ID: {r.id}, 名称: {r.name}")
                
                recipe_id = self.get_input("请输入配方ID: ", input_type=int)
                
                print(f"\n可用原料:")
                for ing in ingredients:
                    print(f"  ID: {ing.id}, 名称: {ing.name}, 单位: {ing.unit}, 单价: {ing.unit_price}")
                
                ingredient_id = self.get_input("请输入原料ID: ", input_type=int)
                quantity = self.get_input("请输入用量: ", input_type=float)
                
                try:
                    ri = self.recipe_service.add_ingredient_to_recipe(
                        recipe_id=recipe_id,
                        ingredient_id=ingredient_id,
                        quantity=quantity
                    )
                    print(f"\n原料添加成功！")
                except Exception as e:
                    print(f"添加失败: {e}")
            
            elif choice == 5:
                # 更新配方信息
                recipe_id = self.get_input("请输入要更新的配方ID: ", input_type=int)
                recipe = self.recipe_service.get_recipe_by_id(recipe_id)
                if not recipe:
                    print(f"\n配方ID {recipe_id} 不存在")
                    continue
                
                print(f"\n当前信息: 名称={recipe.name}, 准备时间={recipe.preparation_time}, 烘焙时间={recipe.baking_time}")
                print("（直接回车保持原值）")
                
                name = self.get_input(f"新名称 [{recipe.name}]: ", default=recipe.name)
                preparation_time = self.get_input(f"新准备时间 [{recipe.preparation_time}]: ", default=recipe.preparation_time, input_type=int)
                baking_time = self.get_input(f"新烘焙时间 [{recipe.baking_time}]: ", default=recipe.baking_time, input_type=int)
                
                try:
                    updated = self.recipe_service.update_recipe(
                        recipe_id,
                        name=name,
                        preparation_time=preparation_time,
                        baking_time=baking_time
                    )
                    print(f"\n配方更新成功！")
                except Exception as e:
                    print(f"更新失败: {e}")
            
            elif choice == 6:
                # 删除配方
                recipe_id = self.get_input("请输入要删除的配方ID: ", input_type=int)
                confirm = self.get_input(f"确认删除配方ID {recipe_id}? (y/n): ")
                if confirm.lower() == 'y':
                    try:
                        if self.recipe_service.delete_recipe(recipe_id):
                            print(f"\n配方删除成功！")
                        else:
                            print(f"\n配方ID {recipe_id} 不存在")
                    except Exception as e:
                        print(f"删除失败: {e}")
            
            elif choice == 7:
                # 计算配方成本
                recipe_id = self.get_input("请输入配方ID: ", input_type=int)
                quantity = self.get_input("请输入生产数量（默认1）: ", default=1, input_type=int)
                
                try:
                    cost = self.recipe_service.calculate_recipe_cost(recipe_id, quantity)
                    print(f"\n配方ID {recipe_id} 生产 {quantity} 份的成本为: {cost:.2f} 元")
                except Exception as e:
                    print(f"计算失败: {e}")
            
            else:
                print("\n无效选项，请重新选择")
    
    def production_management(self):
        """生产计划管理功能"""
        while True:
            self.display_production_menu()
            choice = self.get_input("请选择操作: ", input_type=int)
            
            if choice == 0:
                break
            
            elif choice == 1:
                # 创建生产计划
                recipes = self.recipe_service.get_all_recipes()
                if not recipes:
                    print("\n暂无配方，请先创建配方")
                    continue
                
                print(f"\n可用配方:")
                for r in recipes:
                    print(f"  ID: {r.id}, 名称: {r.name}")
                
                recipe_id = self.get_input("请输入配方ID: ", input_type=int)
                plan_quantity = self.get_input("请输入计划生产数量: ", input_type=int)
                notes = self.get_input("请输入备注（可选）: ", default="")
                
                try:
                    plan = self.production_service.create_production_plan(
                        recipe_id=recipe_id,
                        plan_quantity=plan_quantity,
                        notes=notes if notes else None
                    )
                    print(f"\n生产计划创建成功！计划号: {plan.plan_number}")
                except Exception as e:
                    print(f"创建失败: {e}")
            
            elif choice == 2:
                # 查看所有生产计划
                plans = self.production_service.get_all_production_plans()
                if not plans:
                    print("\n暂无生产计划")
                else:
                    print(f"\n{'ID':<5}{'计划号':<15}{'配方ID':<10}{'计划数量':<10}{'状态':<10}{'计划日期':<12}")
                    print("-"*65)
                    for plan in plans:
                        print(f"{plan.id:<5}{plan.plan_number:<15}{plan.recipe_id:<10}{plan.plan_quantity:<10}{plan.status:<10}{str(plan.plan_date):<12}")
            
            elif choice == 3:
                # 查看待生产计划
                plans = self.production_service.get_production_plans_by_status('待生产')
                if not plans:
                    print("\n暂无待生产计划")
                else:
                    print(f"\n待生产计划:")
                    print(f"{'ID':<5}{'计划号':<15}{'配方ID':<10}{'计划数量':<10}{'计划日期':<12}")
                    print("-"*60)
                    for plan in plans:
                        print(f"{plan.id:<5}{plan.plan_number:<15}{plan.recipe_id:<10}{plan.plan_quantity:<10}{str(plan.plan_date):<12}")
            
            elif choice == 4:
                # 开始生产
                pending_plans = self.production_service.get_production_plans_by_status('待生产')
                if not pending_plans:
                    print("\n没有待生产的计划")
                    continue
                
                print(f"\n待生产计划:")
                for plan in pending_plans:
                    print(f"  ID: {plan.id}, 计划号: {plan.plan_number}, 配方ID: {plan.recipe_id}, 数量: {plan.plan_quantity}")
                
                plan_id = self.get_input("请输入要开始生产的计划ID: ", input_type=int)
                try:
                    plan = self.production_service.start_production(plan_id)
                    if plan:
                        print(f"\n生产已开始！计划 {plan.plan_number} 状态已更新为'生产中'")
                    else:
                        print(f"\n计划ID {plan_id} 不存在")
                except Exception as e:
                    print(f"操作失败: {e}")
            
            elif choice == 5:
                # 完成生产
                in_progress_plans = self.production_service.get_production_plans_by_status('生产中')
                if not in_progress_plans:
                    print("\n没有进行中的生产计划")
                    continue
                
                print(f"\n进行中的计划:")
                for plan in in_progress_plans:
                    print(f"  ID: {plan.id}, 计划号: {plan.plan_number}, 配方ID: {plan.recipe_id}")
                
                plan_id = self.get_input("请输入要完成的计划ID: ", input_type=int)
                try:
                    plan = self.production_service.complete_production(plan_id)
                    if plan:
                        print(f"\n生产已完成！计划 {plan.plan_number} 状态已更新为'已完成'")
                    else:
                        print(f"\n计划ID {plan_id} 不存在")
                except Exception as e:
                    print(f"操作失败: {e}")
            
            elif choice == 6:
                # 更新生产计划
                plan_id = self.get_input("请输入要更新的计划ID: ", input_type=int)
                plan = self.production_service.get_production_plan_by_id(plan_id)
                if not plan:
                    print(f"\n计划ID {plan_id} 不存在")
                    continue
                
                print(f"\n当前信息: 配方ID={plan.recipe_id}, 计划数量={plan.plan_quantity}, 状态={plan.status}")
                print("（直接回车保持原值）")
                
                plan_quantity = self.get_input(f"新计划数量 [{plan.plan_quantity}]: ", default=plan.plan_quantity, input_type=int)
                
                try:
                    updated = self.production_service.update_production_plan(
                        plan_id,
                        plan_quantity=plan_quantity
                    )
                    print(f"\n生产计划更新成功！")
                except Exception as e:
                    print(f"更新失败: {e}")
            
            elif choice == 7:
                # 删除生产计划
                plan_id = self.get_input("请输入要删除的计划ID: ", input_type=int)
                confirm = self.get_input(f"确认删除生产计划ID {plan_id}? (y/n): ")
                if confirm.lower() == 'y':
                    try:
                        if self.production_service.delete_production_plan(plan_id):
                            print(f"\n生产计划删除成功！")
                        else:
                            print(f"\n计划ID {plan_id} 不存在")
                    except Exception as e:
                        print(f"删除失败: {e}")
            
            else:
                print("\n无效选项，请重新选择")
    
    def baking_management(self):
        """烘焙记录管理功能"""
        while True:
            self.display_baking_menu()
            choice = self.get_input("请选择操作: ", input_type=int)
            
            if choice == 0:
                break
            
            elif choice == 1:
                # 创建烘焙记录
                in_progress_plans = self.production_service.get_production_plans_by_status('生产中')
                if not in_progress_plans:
                    print("\n没有进行中的生产计划，请先开始生产")
                    continue
                
                print(f"\n进行中的生产计划:")
                for plan in in_progress_plans:
                    print(f"  ID: {plan.id}, 计划号: {plan.plan_number}, 配方ID: {plan.recipe_id}, 计划数量: {plan.plan_quantity}")
                
                plan_id = self.get_input("请输入生产计划ID: ", input_type=int)
                actual_quantity = self.get_input("请输入实际烘焙数量（必须大于0）: ", input_type=int)
                operator = self.get_input("请输入操作人员（可选）: ", default="")
                notes = self.get_input("请输入备注（可选）: ", default="")
                
                try:
                    record = self.baking_service.create_baking_record(
                        production_plan_id=plan_id,
                        actual_quantity=actual_quantity,
                        operator=operator if operator else None,
                        notes=notes if notes else None
                    )
                    print(f"\n烘焙记录创建成功！记录号: {record.record_number}, 状态: {record.status}")
                except Exception as e:
                    print(f"创建失败: {e}")
            
            elif choice == 2:
                # 查看所有烘焙记录
                records = self.baking_service.get_all_baking_records()
                if not records:
                    print("\n暂无烘焙记录")
                else:
                    print(f"\n{'ID':<5}{'记录号':<15}{'计划ID':<10}{'实际数量':<10}{'状态':<10}{'操作人员':<15}{'开始时间':<20}")
                    print("-"*90)
                    for record in records:
                        start_time = record.baking_start_time.strftime('%Y-%m-%d %H:%M') if record.baking_start_time else '-'
                        print(f"{record.id:<5}{record.record_number:<15}{record.production_plan_id:<10}{record.actual_quantity:<10}{record.status:<10}{record.operator or '-':<15}{start_time:<20}")
            
            elif choice == 3:
                # 查看进行中的烘焙记录
                records = self.baking_service.get_in_progress_records()
                if not records:
                    print("\n暂无进行中的烘焙记录")
                else:
                    print(f"\n进行中的烘焙记录:")
                    print(f"{'ID':<5}{'记录号':<15}{'计划ID':<10}{'实际数量':<10}{'操作人员':<15}{'开始时间':<20}")
                    print("-"*80)
                    for record in records:
                        start_time = record.baking_start_time.strftime('%Y-%m-%d %H:%M') if record.baking_start_time else '-'
                        print(f"{record.id:<5}{record.record_number:<15}{record.production_plan_id:<10}{record.actual_quantity:<10}{record.operator or '-':<15}{start_time:<20}")
            
            elif choice == 4:
                # 查看已完成的烘焙记录
                records = self.baking_service.get_completed_records()
                if not records:
                    print("\n暂无已完成的烘焙记录")
                else:
                    print(f"\n已完成的烘焙记录:")
                    print(f"{'ID':<5}{'记录号':<15}{'计划ID':<10}{'实际数量':<10}{'操作人员':<15}{'完成时间':<20}")
                    print("-"*80)
                    for record in records:
                        end_time = record.baking_end_time.strftime('%Y-%m-%d %H:%M') if record.baking_end_time else '-'
                        print(f"{record.id:<5}{record.record_number:<15}{record.production_plan_id:<10}{record.actual_quantity:<10}{record.operator or '-':<15}{end_time:<20}")
            
            elif choice == 5:
                # 查看烘焙记录详情
                record_id = self.get_input("请输入烘焙记录ID: ", input_type=int)
                try:
                    detail = self.baking_service.get_baking_record_detail(record_id)
                    if not detail:
                        print(f"\n记录ID {record_id} 不存在")
                        continue
                    
                    print(f"\n{'='*60}")
                    print(f"烘焙记录详情 - {detail['record_number']}")
                    print(f"{'='*60}")
                    print(f"ID: {detail['id']}")
                    print(f"生产计划ID: {detail['production_plan_id']}")
                    print(f"实际烘焙数量: {detail['actual_quantity']}")
                    print(f"状态: {detail['status']}")
                    print(f"操作人员: {detail['operator'] or '-'}")
                    print(f"开始时间: {detail['baking_start_time'].strftime('%Y-%m-%d %H:%M') if detail['baking_start_time'] else '-'}")
                    print(f"结束时间: {detail['baking_end_time'].strftime('%Y-%m-%d %H:%M') if detail['baking_end_time'] else '-'}")
                    print(f"烘焙时长: {detail['baking_duration_minutes']} 分钟" if detail['baking_duration_minutes'] else '')
                    print(f"总损耗数量: {detail['total_waste']}")
                    print(f"损耗率: {detail['waste_rate']}%")
                    print(f"已入库数量: {detail['total_finished']}")
                    print(f"可用数量: {detail['available_quantity']}")
                    print(f"备注: {detail['notes'] or '-'}")
                    
                    if detail['waste_records']:
                        print(f"\n损耗记录:")
                        print(f"{'ID':<5}{'损耗号':<15}{'数量':<10}{'原因':<20}{'日期':<12}")
                        print("-"*65)
                        for wr in detail['waste_records']:
                            print(f"{wr['id']:<5}{wr['waste_number']:<15}{wr['waste_quantity']:<10}{wr['waste_reason']:<20}{str(wr['waste_date']):<12}")
                    
                    if detail['finished_products']:
                        print(f"\n成品记录:")
                        print(f"{'ID':<5}{'产品号':<15}{'入库数量':<10}{'当前库存':<10}{'单价':<10}{'状态':<10}")
                        print("-"*65)
                        for fp in detail['finished_products']:
                            print(f"{fp['id']:<5}{fp['product_number']:<15}{fp['quantity']:<10}{fp['stock_quantity']:<10}{fp['unit_price']:<10}{fp['status']:<10}")
                            
                except Exception as e:
                    print(f"查询失败: {e}")
            
            elif choice == 6:
                # 完成烘焙
                records = self.baking_service.get_in_progress_records()
                
                if not records:
                    print("\n没有进行中的烘焙记录")
                    continue
                
                print(f"\n进行中的烘焙记录:")
                for record in records:
                    print(f"  ID: {record.id}, 记录号: {record.record_number}, 计划ID: {record.production_plan_id}, 实际数量: {record.actual_quantity}")
                
                record_id = self.get_input("请输入要完成的烘焙记录ID: ", input_type=int)
                try:
                    record = self.baking_service.finish_baking(record_id)
                    if record:
                        print(f"\n烘焙已完成！记录 {record.record_number} 状态已更新为'已完成'")
                    else:
                        print(f"\n记录ID {record_id} 不存在")
                except Exception as e:
                    print(f"操作失败: {e}")
            
            elif choice == 7:
                # 取消烘焙
                records = self.baking_service.get_in_progress_records()
                
                if not records:
                    print("\n没有进行中的烘焙记录")
                    continue
                
                print(f"\n进行中的烘焙记录:")
                for record in records:
                    print(f"  ID: {record.id}, 记录号: {record.record_number}, 计划ID: {record.production_plan_id}, 实际数量: {record.actual_quantity}")
                
                record_id = self.get_input("请输入要取消的烘焙记录ID: ", input_type=int)
                cancel_reason = self.get_input("请输入取消原因（可选）: ", default="")
                
                try:
                    record = self.baking_service.cancel_baking(record_id, cancel_reason if cancel_reason else None)
                    if record:
                        print(f"\n烘焙已取消！记录 {record.record_number} 状态已更新为'已取消'")
                    else:
                        print(f"\n记录ID {record_id} 不存在")
                except Exception as e:
                    print(f"操作失败: {e}")
            
            elif choice == 8:
                # 更新烘焙记录
                record_id = self.get_input("请输入要更新的记录ID: ", input_type=int)
                record = self.baking_service.get_baking_record_by_id(record_id)
                if not record:
                    print(f"\n记录ID {record_id} 不存在")
                    continue
                
                print(f"\n当前信息:")
                print(f"  实际数量: {record.actual_quantity}")
                print(f"  操作人员: {record.operator or '-'}")
                print(f"  状态: {record.status}")
                print(f"  备注: {record.notes or '-'}")
                
                if record.status == '已完成':
                    print("\n⚠️  注意：已完成的记录只能修改备注")
                    notes = self.get_input(f"新备注（直接回车保持原值）: ", default=record.notes)
                    try:
                        updated = self.baking_service.update_baking_record(
                            record_id,
                            notes=notes
                        )
                        print(f"\n烘焙记录更新成功！")
                    except Exception as e:
                        print(f"更新失败: {e}")
                else:
                    print("\n（直接回车保持原值）")
                    actual_quantity = self.get_input(f"新实际数量 [{record.actual_quantity}]: ", default=record.actual_quantity, input_type=int)
                    operator = self.get_input(f"新操作人员 [{record.operator or '-'}]: ", default=record.operator)
                    notes = self.get_input(f"新备注 [{record.notes or '-'}]: ", default=record.notes)
                    
                    try:
                        updated = self.baking_service.update_baking_record(
                            record_id,
                            actual_quantity=actual_quantity,
                            operator=operator if operator else None,
                            notes=notes if notes else None
                        )
                        print(f"\n烘焙记录更新成功！")
                    except Exception as e:
                        print(f"更新失败: {e}")
            
            elif choice == 9:
                # 删除烘焙记录
                record_id = self.get_input("请输入要删除的记录ID: ", input_type=int)
                force = self.get_input("是否强制删除关联数据（损耗/成品）? (y/n): ")
                
                try:
                    success, message = self.baking_service.delete_baking_record(
                        record_id, 
                        force=(force.lower() == 'y')
                    )
                    if success:
                        print(f"\n删除成功！")
                    else:
                        print(f"\n删除失败: {message}")
                except Exception as e:
                    print(f"删除失败: {e}")
            
            elif choice == 10:
                # 查看烘焙统计
                print("\n请选择统计时间段:")
                print("1. 全部时间")
                print("2. 指定日期范围")
                
                period_choice = self.get_input("请选择: ", input_type=int, default=1)
                
                start_date = None
                end_date = None
                
                if period_choice == 2:
                    start_str = self.get_input("请输入开始日期 (YYYY-MM-DD): ")
                    end_str = self.get_input("请输入结束日期 (YYYY-MM-DD): ")
                    try:
                        start_date = datetime.strptime(start_str, '%Y-%m-%d').date()
                        end_date = datetime.strptime(end_str, '%Y-%m-%d').date()
                    except Exception as e:
                        print(f"日期格式错误: {e}")
                        continue
                
                try:
                    stats = self.baking_service.get_baking_statistics(start_date, end_date)
                    
                    print(f"\n{'='*60}")
                    print(f"烘焙统计报表")
                    print(f"{'='*60}")
                    print(f"统计范围: {stats['period']['start_date'] or '全部'} 至 {stats['period']['end_date'] or '全部'}")
                    print(f"\n【汇总数据】")
                    print(f"  总烘焙记录数: {stats['summary']['total_records']}")
                    print(f"  总烘焙数量: {stats['summary']['total_quantity']}")
                    print(f"  总损耗数量: {stats['summary']['total_waste_quantity']}")
                    print(f"  损耗率: {stats['summary']['waste_rate']}%")
                    print(f"  平均烘焙时长: {stats['summary']['avg_baking_time_minutes']} 分钟")
                    
                    print(f"\n【状态分布】")
                    print(f"  进行中: {stats['status_breakdown']['in_progress']}")
                    print(f"  已完成: {stats['status_breakdown']['completed']}")
                    print(f"  已取消: {stats['status_breakdown']['cancelled']}")
                    
                    if stats['waste_by_reason']:
                        print(f"\n【损耗原因统计】")
                        print(f"{'原因':<20}{'次数':<10}{'数量':<10}")
                        print("-"*40)
                        for reason, data in stats['waste_by_reason'].items():
                            print(f"{reason:<20}{data['count']:<10}{data['quantity']:<10}")
                            
                except Exception as e:
                    print(f"统计失败: {e}")
            
            else:
                print("\n无效选项，请重新选择")
    
    def waste_management(self):
        """损耗登记管理功能"""
        while True:
            self.display_waste_menu()
            choice = self.get_input("请选择操作: ", input_type=int)
            
            if choice == 0:
                break
            
            elif choice == 1:
                # 登记损耗
                records = self.baking_service.get_all_baking_records()
                if not records:
                    print("\n暂无烘焙记录")
                    continue
                
                print(f"\n可用烘焙记录:")
                for record in records:
                    print(f"  ID: {record.id}, 记录号: {record.record_number}, 实际数量: {record.actual_quantity}, 状态: {record.status}")
                
                baking_record_id = self.get_input("请输入烘焙记录ID: ", input_type=int)
                waste_quantity = self.get_input("请输入损耗数量（必须大于0）: ", input_type=int)
                waste_reason = self.get_input("请输入损耗原因: ")
                notes = self.get_input("请输入备注（可选）: ", default="")
                
                try:
                    waste = self.baking_service.create_waste_record(
                        baking_record_id=baking_record_id,
                        waste_quantity=waste_quantity,
                        waste_reason=waste_reason,
                        notes=notes if notes else None
                    )
                    print(f"\n损耗登记成功！损耗号: {waste.waste_number}")
                except Exception as e:
                    print(f"登记失败: {e}")
            
            elif choice == 2:
                # 查看所有损耗记录
                wastes = self.baking_service.get_all_waste_records()
                if not wastes:
                    print("\n暂无损耗记录")
                else:
                    print(f"\n{'ID':<5}{'损耗号':<15}{'烘焙记录ID':<12}{'损耗数量':<10}{'损耗原因':<20}{'损耗日期':<12}")
                    print("-"*80)
                    for waste in wastes:
                        print(f"{waste.id:<5}{waste.waste_number:<15}{waste.baking_record_id:<12}{waste.waste_quantity:<10}{waste.waste_reason:<20}{str(waste.waste_date):<12}")
            
            elif choice == 3:
                # 查看某烘焙记录的损耗
                baking_record_id = self.get_input("请输入烘焙记录ID: ", input_type=int)
                wastes = self.baking_service.get_waste_records_by_baking_record(baking_record_id)
                
                if not wastes:
                    print(f"\n烘焙记录ID {baking_record_id} 无损耗记录")
                else:
                    print(f"\n烘焙记录ID {baking_record_id} 的损耗记录:")
                    print(f"{'ID':<5}{'损耗号':<15}{'损耗数量':<10}{'损耗原因':<20}{'损耗日期':<12}")
                    print("-"*70)
                    for waste in wastes:
                        print(f"{waste.id:<5}{waste.waste_number:<15}{waste.waste_quantity:<10}{waste.waste_reason:<20}{str(waste.waste_date):<12}")
            
            elif choice == 4:
                # 按原因查询损耗记录
                keyword = self.get_input("请输入损耗原因关键词: ")
                wastes = self.baking_service.get_waste_records_by_reason(keyword)
                
                if not wastes:
                    print(f"\n没有找到包含关键词 '{keyword}' 的损耗记录")
                else:
                    print(f"\n包含关键词 '{keyword}' 的损耗记录:")
                    print(f"{'ID':<5}{'损耗号':<15}{'烘焙记录ID':<12}{'损耗数量':<10}{'损耗原因':<20}{'损耗日期':<12}")
                    print("-"*80)
                    for waste in wastes:
                        print(f"{waste.id:<5}{waste.waste_number:<15}{waste.baking_record_id:<12}{waste.waste_quantity:<10}{waste.waste_reason:<20}{str(waste.waste_date):<12}")
            
            elif choice == 5:
                # 更新损耗记录
                waste_id = self.get_input("请输入要更新的损耗记录ID: ", input_type=int)
                waste = self.baking_service.get_waste_record_by_id(waste_id)
                
                if not waste:
                    print(f"\n损耗记录ID {waste_id} 不存在")
                    continue
                
                print(f"\n当前信息:")
                print(f"  损耗数量: {waste.waste_quantity}")
                print(f"  损耗原因: {waste.waste_reason}")
                print(f"  损耗日期: {waste.waste_date}")
                print(f"  备注: {waste.notes or '-'}")
                print("\n（直接回车保持原值）")
                
                waste_quantity = self.get_input(f"新损耗数量 [{waste.waste_quantity}]: ", default=waste.waste_quantity, input_type=int)
                waste_reason = self.get_input(f"新损耗原因 [{waste.waste_reason}]: ", default=waste.waste_reason)
                notes = self.get_input(f"新备注 [{waste.notes or '-'}]: ", default=waste.notes)
                
                try:
                    updated = self.baking_service.update_waste_record(
                        waste_id,
                        waste_quantity=waste_quantity,
                        waste_reason=waste_reason,
                        notes=notes if notes else None
                    )
                    if updated:
                        print(f"\n损耗记录更新成功！")
                except Exception as e:
                    print(f"更新失败: {e}")
            
            elif choice == 6:
                # 删除损耗记录
                waste_id = self.get_input("请输入要删除的损耗记录ID: ", input_type=int)
                confirm = self.get_input(f"确认删除损耗记录ID {waste_id}? (y/n): ")
                
                if confirm.lower() == 'y':
                    try:
                        success, message = self.baking_service.delete_waste_record(waste_id)
                        if success:
                            print(f"\n删除成功！")
                        else:
                            print(f"\n删除失败: {message}")
                    except Exception as e:
                        print(f"删除失败: {e}")
            
            else:
                print("\n无效选项，请重新选择")
    
    def inventory_management(self):
        """成品入库管理功能"""
        while True:
            self.display_inventory_menu()
            choice = self.get_input("请选择操作: ", input_type=int)
            
            if choice == 0:
                break
            
            elif choice == 1:
                # 成品入库
                records = self.baking_service.get_all_baking_records()
                finished = [r for r in records if r.baking_end_time is not None]
                
                if not finished:
                    print("\n没有已完成的烘焙记录")
                    continue
                
                print(f"\n已完成的烘焙记录:")
                for record in finished:
                    print(f"  ID: {record.id}, 记录号: {record.record_number}, 实际数量: {record.actual_quantity}")
                
                baking_record_id = self.get_input("请输入烘焙记录ID: ", input_type=int)
                quantity = self.get_input("请输入入库数量: ", input_type=int)
                unit_price = self.get_input("请输入单价（可选，默认0）: ", default=0, input_type=float)
                storage_location = self.get_input("请输入存储位置（可选）: ", default="")
                expiry_days = self.get_input("请输入保质期天数（默认3）: ", default=3, input_type=int)
                notes = self.get_input("请输入备注（可选）: ", default="")
                
                try:
                    product = self.inventory_service.create_finished_product(
                        baking_record_id=baking_record_id,
                        quantity=quantity,
                        unit_price=unit_price,
                        storage_location=storage_location if storage_location else None,
                        expiry_days=expiry_days,
                        notes=notes if notes else None
                    )
                    print(f"\n成品入库成功！产品号: {product.product_number}")
                except Exception as e:
                    print(f"入库失败: {e}")
            
            elif choice == 2:
                # 查看所有成品
                products = self.inventory_service.get_all_finished_products()
                if not products:
                    print("\n暂无成品记录")
                else:
                    print(f"\n{'ID':<5}{'产品号':<15}{'烘焙记录ID':<12}{'入库数量':<10}{'库存数量':<10}{'单价':<10}{'状态':<10}")
                    print("-"*80)
                    for product in products:
                        print(f"{product.id:<5}{product.product_number:<15}{product.baking_record_id:<12}{product.quantity:<10}{product.stock_quantity:<10}{product.unit_price:<10}{product.status:<10}")
            
            elif choice == 3:
                # 查看即将过期成品
                days = self.get_input("请输入预警天数（默认2）: ", default=2, input_type=int)
                products = self.inventory_service.get_expiring_products(days)
                
                if not products:
                    print(f"\n{days}天内没有即将过期的成品")
                else:
                    print(f"\n即将过期的成品（{days}天内）:")
                    print(f"{'ID':<5}{'产品号':<15}{'库存数量':<10}{'保质期':<15}{'状态':<10}")
                    print("-"*60)
                    for product in products:
                        print(f"{product.id:<5}{product.product_number:<15}{product.stock_quantity:<10}{str(product.expiry_date):<15}{product.status:<10}")
            
            elif choice == 4:
                # 查看已过期成品
                products = self.inventory_service.get_expired_products()
                
                if not products:
                    print("\n没有已过期的成品")
                else:
                    print(f"\n已过期的成品:")
                    print(f"{'ID':<5}{'产品号':<15}{'库存数量':<10}{'过期日期':<15}")
                    print("-"*55)
                    for product in products:
                        print(f"{product.id:<5}{product.product_number:<15}{product.stock_quantity:<10}{str(product.expiry_date):<15}")
            
            elif choice == 5:
                # 更新库存（销售/退货）
                products = self.inventory_service.get_finished_products_by_status('在库')
                if not products:
                    print("\n没有在库的成品")
                    continue
                
                print(f"\n在库成品:")
                for product in products:
                    print(f"  ID: {product.id}, 产品号: {product.product_number}, 库存: {product.stock_quantity}")
                
                product_id = self.get_input("请输入产品ID: ", input_type=int)
                operation = self.get_input("请选择操作（1-销售，2-退货）: ", input_type=int)
                quantity = self.get_input("请输入数量: ", input_type=int)
                
                is_sale = operation == 1
                
                try:
                    product = self.inventory_service.update_stock(product_id, quantity, is_sale)
                    if product:
                        if is_sale:
                            print(f"\n销售成功！产品 {product.product_number} 剩余库存: {product.stock_quantity}")
                        else:
                            print(f"\n退货成功！产品 {product.product_number} 当前库存: {product.stock_quantity}")
                    else:
                        print(f"\n产品ID {product_id} 不存在")
                except Exception as e:
                    print(f"操作失败: {e}")
            
            elif choice == 6:
                # 标记为过期
                products = self.inventory_service.get_finished_products_by_status('在库')
                if not products:
                    print("\n没有在库的成品")
                    continue
                
                print(f"\n在库成品:")
                for product in products:
                    print(f"  ID: {product.id}, 产品号: {product.product_number}, 库存: {product.stock_quantity}")
                
                product_id = self.get_input("请输入要标记为过期的产品ID: ", input_type=int)
                try:
                    product = self.inventory_service.mark_as_expired(product_id)
                    if product:
                        print(f"\n产品 {product.product_number} 已标记为过期")
                    else:
                        print(f"\n产品ID {product_id} 不存在")
                except Exception as e:
                    print(f"操作失败: {e}")
            
            else:
                print("\n无效选项，请重新选择")
    
    def cost_management(self):
        """成本核算管理功能"""
        while True:
            self.display_cost_menu()
            choice = self.get_input("请选择操作: ", input_type=int)
            
            if choice == 0:
                break
            
            elif choice == 1:
                # 创建成本核算记录
                recipes = self.recipe_service.get_all_recipes()
                if not recipes:
                    print("\n暂无配方")
                    continue
                
                print(f"\n可用配方:")
                for r in recipes:
                    print(f"  ID: {r.id}, 名称: {r.name}")
                
                recipe_id = self.get_input("请输入配方ID: ", input_type=int)
                production_quantity = self.get_input("请输入生产数量: ", input_type=int)
                notes = self.get_input("请输入备注（可选）: ", default="")
                
                try:
                    calculation = self.cost_service.create_cost_calculation(
                        recipe_id=recipe_id,
                        production_quantity=production_quantity,
                        notes=notes if notes else None
                    )
                    print(f"\n成本核算记录创建成功！核算号: {calculation.calculation_number}")
                    print(f"  原料成本: {calculation.ingredient_cost:.2f} 元")
                    print(f"  人工成本: {calculation.labor_cost:.2f} 元")
                    print(f"  其他成本: {calculation.other_cost:.2f} 元")
                    print(f"  总成本: {calculation.total_cost:.2f} 元")
                    print(f"  单位成本: {calculation.unit_cost:.2f} 元")
                except Exception as e:
                    print(f"创建失败: {e}")
            
            elif choice == 2:
                # 查看所有成本核算记录
                calculations = self.cost_service.get_all_cost_calculations()
                if not calculations:
                    print("\n暂无成本核算记录")
                else:
                    print(f"\n{'ID':<5}{'核算号':<15}{'配方ID':<10}{'生产数量':<10}{'总成本':<12}{'单位成本':<12}{'核算日期':<12}")
                    print("-"*85)
                    for calc in calculations:
                        print(f"{calc.id:<5}{calc.calculation_number:<15}{calc.recipe_id:<10}{calc.production_quantity:<10}{calc.total_cost:<12}{calc.unit_cost:<12}{str(calc.calculation_date):<12}")
            
            elif choice == 3:
                # 查看某配方的成本核算
                recipe_id = self.get_input("请输入配方ID: ", input_type=int)
                calculations = self.cost_service.get_cost_calculations_by_recipe(recipe_id)
                
                if not calculations:
                    print(f"\n配方ID {recipe_id} 无成本核算记录")
                else:
                    print(f"\n配方ID {recipe_id} 的成本核算记录:")
                    print(f"{'ID':<5}{'核算号':<15}{'生产数量':<10}{'总成本':<12}{'单位成本':<12}{'核算日期':<12}")
                    print("-"*75)
                    for calc in calculations:
                        print(f"{calc.id:<5}{calc.calculation_number:<15}{calc.production_quantity:<10}{calc.total_cost:<12}{calc.unit_cost:<12}{str(calc.calculation_date):<12}")
            
            elif choice == 4:
                # 计算生产效率
                records = self.baking_service.get_all_baking_records()
                if not records:
                    print("\n暂无烘焙记录")
                    continue
                
                print(f"\n可用烘焙记录:")
                for record in records:
                    print(f"  ID: {record.id}, 记录号: {record.record_number}, 实际数量: {record.actual_quantity}")
                
                baking_record_id = self.get_input("请输入烘焙记录ID: ", input_type=int)
                
                try:
                    efficiency = self.cost_service.calculate_production_efficiency(baking_record_id)
                    print(f"\n{'='*50}")
                    print("生产效率分析")
                    print(f"{'='*50}")
                    print(f"实际烘焙数量: {efficiency['actual_quantity']}")
                    print(f"总损耗数量: {efficiency['total_waste']}")
                    print(f"损耗率: {efficiency['waste_rate']}%")
                    print(f"产出率: {efficiency['yield_rate']}%")
                    
                    if efficiency['waste_records']:
                        print(f"\n损耗明细:")
                        for wr in efficiency['waste_records']:
                            print(f"  - {wr['waste_number']}: 数量 {wr['waste_quantity']}, 原因: {wr['waste_reason']}")
                except Exception as e:
                    print(f"计算失败: {e}")
            
            elif choice == 5:
                # 查看成本明细
                recipes = self.recipe_service.get_all_recipes()
                if not recipes:
                    print("\n暂无配方")
                    continue
                
                print(f"\n可用配方:")
                for r in recipes:
                    print(f"  ID: {r.id}, 名称: {r.name}")
                
                recipe_id = self.get_input("请输入配方ID: ", input_type=int)
                production_quantity = self.get_input("请输入生产数量（默认1）: ", default=1, input_type=int)
                
                try:
                    breakdown = self.cost_service.get_cost_breakdown(recipe_id, production_quantity)
                    print(f"\n{'='*60}")
                    print("成本明细分析")
                    print(f"{'='*60}")
                    print(f"配方名称: {breakdown['recipe_name']}")
                    print(f"生产数量: {breakdown['production_quantity']}")
                    print(f"\n成本构成:")
                    print(f"  原料成本: {breakdown['cost_breakdown']['ingredient_cost']:.2f} 元 ({breakdown['cost_breakdown']['ingredient_percentage']}%)")
                    print(f"  人工成本: {breakdown['cost_breakdown']['labor_cost']:.2f} 元 ({breakdown['cost_breakdown']['labor_percentage']}%)")
                    print(f"  其他成本: {breakdown['cost_breakdown']['other_cost']:.2f} 元 ({breakdown['cost_breakdown']['other_percentage']}%)")
                    print(f"\n总成本: {breakdown['total_cost']:.2f} 元")
                    print(f"单位成本: {breakdown['unit_cost']:.2f} 元")
                except Exception as e:
                    print(f"计算失败: {e}")
            
            else:
                print("\n无效选项，请重新选择")
    
    def init_test_data(self):
        """初始化测试数据"""
        print("\n正在初始化测试数据...")
        
        try:
            # 添加原料
            print("\n1. 添加原料...")
            ingredients_data = [
                {"name": "面粉", "unit": "千克", "stock_quantity": 50.0, "unit_price": 5.0, "supplier": "粮油供应商A"},
                {"name": "鸡蛋", "unit": "个", "stock_quantity": 200, "unit_price": 1.5, "supplier": "禽蛋供应商B"},
                {"name": "牛奶", "unit": "升", "stock_quantity": 30.0, "unit_price": 8.0, "supplier": "乳业公司C"},
                {"name": "白糖", "unit": "千克", "stock_quantity": 20.0, "unit_price": 10.0, "supplier": "粮油供应商A"},
                {"name": "黄油", "unit": "千克", "stock_quantity": 15.0, "unit_price": 50.0, "supplier": "进口食品公司D"},
                {"name": "酵母", "unit": "克", "stock_quantity": 500, "unit_price": 0.1, "supplier": "烘焙原料店E"},
            ]
            
            ingredient_ids = []
            for ing_data in ingredients_data:
                ing = self.ingredient_service.create_ingredient(**ing_data)
                ingredient_ids.append(ing.id)
                print(f"   添加: {ing_data['name']}")
            
            # 创建配方
            print("\n2. 创建配方...")
            
            # 基础蛋糕配方
            cake_recipe = self.recipe_service.create_recipe(
                name="基础戚风蛋糕",
                description="经典的戚风蛋糕配方，口感松软",
                preparation_time=30,
                baking_time=45,
                servings=8,
                difficulty="中等",
                instructions="1. 分离蛋黄蛋白；2. 打发蛋白；3. 混合蛋黄糊；4. 翻拌均匀；5. 入模烘烤"
            )
            print(f"   创建配方: {cake_recipe.name}")
            
            # 添加配方原料
            # 面粉 100克 = 0.1千克
            self.recipe_service.add_ingredient_to_recipe(cake_recipe.id, ingredient_ids[0], 0.1)
            # 鸡蛋 4个
            self.recipe_service.add_ingredient_to_recipe(cake_recipe.id, ingredient_ids[1], 4)
            # 牛奶 50毫升 = 0.05升
            self.recipe_service.add_ingredient_to_recipe(cake_recipe.id, ingredient_ids[2], 0.05)
            # 白糖 80克 = 0.08千克
            self.recipe_service.add_ingredient_to_recipe(cake_recipe.id, ingredient_ids[3], 0.08)
            # 黄油 30克 = 0.03千克
            self.recipe_service.add_ingredient_to_recipe(cake_recipe.id, ingredient_ids[4], 0.03)
            
            # 吐司面包配方
            bread_recipe = self.recipe_service.create_recipe(
                name="牛奶吐司面包",
                description="柔软的牛奶吐司，适合早餐",
                preparation_time=60,
                baking_time=35,
                servings=10,
                difficulty="中等",
                instructions="1. 揉面至扩展阶段；2. 基础发酵；3. 整形；4. 最后发酵；5. 烘烤"
            )
            print(f"   创建配方: {bread_recipe.name}")
            
            # 添加配方原料
            # 面粉 250克 = 0.25千克
            self.recipe_service.add_ingredient_to_recipe(bread_recipe.id, ingredient_ids[0], 0.25)
            # 鸡蛋 1个
            self.recipe_service.add_ingredient_to_recipe(bread_recipe.id, ingredient_ids[1], 1)
            # 牛奶 150毫升 = 0.15升
            self.recipe_service.add_ingredient_to_recipe(bread_recipe.id, ingredient_ids[2], 0.15)
            # 白糖 30克 = 0.03千克
            self.recipe_service.add_ingredient_to_recipe(bread_recipe.id, ingredient_ids[3], 0.03)
            # 黄油 25克 = 0.025千克
            self.recipe_service.add_ingredient_to_recipe(bread_recipe.id, ingredient_ids[4], 0.025)
            # 酵母 3克
            self.recipe_service.add_ingredient_to_recipe(bread_recipe.id, ingredient_ids[5], 3)
            
            # 创建生产计划
            print("\n3. 创建生产计划...")
            plan1 = self.production_service.create_production_plan(
                recipe_id=cake_recipe.id,
                plan_quantity=50,
                notes="上午订单"
            )
            print(f"   创建生产计划: {plan1.plan_number}")
            
            plan2 = self.production_service.create_production_plan(
                recipe_id=bread_recipe.id,
                plan_quantity=30,
                notes="下午订单"
            )
            print(f"   创建生产计划: {plan2.plan_number}")
            
            # 开始生产
            self.production_service.start_production(plan1.id)
            print(f"   开始生产: {plan1.plan_number}")
            
            print("\n测试数据初始化完成！")
            print("\n已创建的测试数据:")
            print("  - 6种原料（面粉、鸡蛋、牛奶、白糖、黄油、酵母）")
            print("  - 2个配方（基础戚风蛋糕、牛奶吐司面包）")
            print("  - 2个生产计划")
            print("  - 1个进行中的生产")
            
        except Exception as e:
            print(f"初始化测试数据失败: {e}")
    
    def run(self):
        """运行系统"""
        print("\n欢迎使用烘焙店生产管理系统！")
        print("系统正在初始化数据库...")
        init_db()
        print("数据库初始化完成！")
        
        while True:
            self.display_menu()
            choice = self.get_input("请选择操作: ", input_type=int)
            
            if choice == 0:
                print("\n感谢使用，再见！")
                self.close()
                break
            
            elif choice == 1:
                self.ingredient_management()
            
            elif choice == 2:
                self.recipe_management()
            
            elif choice == 3:
                self.production_management()
            
            elif choice == 4:
                self.baking_management()
            
            elif choice == 5:
                self.waste_management()
            
            elif choice == 6:
                self.inventory_management()
            
            elif choice == 7:
                self.cost_management()
            
            elif choice == 8:
                self.init_test_data()
            
            else:
                print("\n无效选项，请重新选择")


def main():
    """主函数"""
    system = BakeryManagementSystem()
    try:
        system.run()
    except KeyboardInterrupt:
        print("\n\n程序被中断，正在退出...")
        system.close()
        sys.exit(0)


if __name__ == "__main__":
    main()
