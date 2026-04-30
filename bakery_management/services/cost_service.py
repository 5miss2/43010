#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
成本核算管理服务
"""

from datetime import datetime, date
from typing import List, Optional, Dict
from sqlalchemy.orm import Session
from ..models import CostCalculation, Recipe, RecipeIngredient, BakingRecord, WasteRecord
from ..database import SessionLocal


class CostService:
    """成本核算管理服务类"""
    
    def __init__(self):
        self.db: Session = SessionLocal()
    
    def calculate_ingredient_cost(self, recipe_id: int, quantity: int = 1) -> float:
        """计算原料成本"""
        recipe = self.db.query(Recipe).filter(Recipe.id == recipe_id).first()
        if not recipe:
            raise ValueError(f"配方ID {recipe_id} 不存在")
        
        total_cost = 0.0
        
        for ri in recipe.recipe_ingredients:
            ingredient = ri.ingredient
            # 计算该原料的成本：用量 * 单价
            cost = ri.quantity * ingredient.unit_price
            total_cost += cost
        
        return total_cost * quantity
    
    def calculate_labor_cost(self, preparation_time: int, baking_time: int, 
                             quantity: int = 1, hourly_rate: float = 30.0) -> float:
        """计算人工成本
        
        参数:
            preparation_time: 准备时间（分钟）
            baking_time: 烘焙时间（分钟）
            quantity: 生产数量
            hourly_rate: 每小时人工成本（元）
        """
        total_minutes = preparation_time + baking_time
        # 计算人工成本：(总分钟数 / 60) * 每小时费率 * 生产数量系数
        # 假设数量增加时人工成本按一定比例增加
        labor_cost = (total_minutes / 60.0) * hourly_rate * (1 + (quantity - 1) * 0.1)
        return round(labor_cost, 2)
    
    def calculate_other_cost(self, quantity: int = 1, base_cost: float = 2.0) -> float:
        """计算其他成本（水电、包装等）
        
        参数:
            quantity: 生产数量
            base_cost: 基础其他成本
        """
        # 其他成本随数量增加而增加，但有规模效应
        other_cost = base_cost * (1 + (quantity - 1) * 0.5)
        return round(other_cost, 2)
    
    def create_cost_calculation(self, recipe_id: int, production_quantity: int,
                                labor_cost: float = 0.0, other_cost: float = 0.0,
                                calculation_date: date = None, notes: str = None) -> CostCalculation:
        """创建成本核算记录"""
        try:
            # 检查配方是否存在
            recipe = self.db.query(Recipe).filter(Recipe.id == recipe_id).first()
            if not recipe:
                raise ValueError(f"配方ID {recipe_id} 不存在")
            
            if calculation_date is None:
                calculation_date = date.today()
            
            # 计算原料成本
            ingredient_cost = self.calculate_ingredient_cost(recipe_id, production_quantity)
            
            # 如果没有提供人工成本，自动计算
            if labor_cost == 0.0:
                labor_cost = self.calculate_labor_cost(
                    recipe.preparation_time, 
                    recipe.baking_time,
                    production_quantity
                )
            
            # 如果没有提供其他成本，自动计算
            if other_cost == 0.0:
                other_cost = self.calculate_other_cost(production_quantity)
            
            # 计算总成本和单位成本
            total_cost = ingredient_cost + labor_cost + other_cost
            unit_cost = total_cost / production_quantity if production_quantity > 0 else 0.0
            
            # 生成核算号
            calculation_count = self.db.query(CostCalculation).count() + 1
            calculation_number = f"CC{datetime.now().strftime('%Y%m%d')}{calculation_count:04d}"
            
            cost_calculation = CostCalculation(
                calculation_number=calculation_number,
                recipe_id=recipe_id,
                production_quantity=production_quantity,
                ingredient_cost=ingredient_cost,
                labor_cost=labor_cost,
                other_cost=other_cost,
                total_cost=total_cost,
                unit_cost=round(unit_cost, 2),
                calculation_date=calculation_date,
                notes=notes
            )
            
            self.db.add(cost_calculation)
            self.db.commit()
            self.db.refresh(cost_calculation)
            return cost_calculation
        except Exception as e:
            self.db.rollback()
            raise e
    
    def get_cost_calculation_by_id(self, calculation_id: int) -> Optional[CostCalculation]:
        """根据ID获取成本核算记录"""
        return self.db.query(CostCalculation).filter(CostCalculation.id == calculation_id).first()
    
    def get_cost_calculation_by_number(self, calculation_number: str) -> Optional[CostCalculation]:
        """根据核算号获取成本核算记录"""
        return self.db.query(CostCalculation).filter(CostCalculation.calculation_number == calculation_number).first()
    
    def get_all_cost_calculations(self) -> List[CostCalculation]:
        """获取所有成本核算记录"""
        return self.db.query(CostCalculation).order_by(CostCalculation.created_at.desc()).all()
    
    def get_cost_calculations_by_recipe(self, recipe_id: int) -> List[CostCalculation]:
        """根据配方获取成本核算记录"""
        return self.db.query(CostCalculation).filter(
            CostCalculation.recipe_id == recipe_id
        ).order_by(CostCalculation.created_at.desc()).all()
    
    def get_cost_calculations_by_date(self, calculation_date: date) -> List[CostCalculation]:
        """根据日期获取成本核算记录"""
        return self.db.query(CostCalculation).filter(
            CostCalculation.calculation_date == calculation_date
        ).order_by(CostCalculation.created_at.desc()).all()
    
    def calculate_production_efficiency(self, baking_record_id: int) -> Dict:
        """计算生产效率
        
        计算烘焙记录的生产效率，包括：
        - 损耗率
        - 实际产出率
        """
        baking_record = self.db.query(BakingRecord).filter(
            BakingRecord.id == baking_record_id
        ).first()
        
        if not baking_record:
            raise ValueError(f"烘焙记录ID {baking_record_id} 不存在")
        
        # 获取损耗记录
        waste_records = self.db.query(WasteRecord).filter(
            WasteRecord.baking_record_id == baking_record_id
        ).all()
        
        total_waste = sum(wr.waste_quantity for wr in waste_records)
        actual_quantity = baking_record.actual_quantity
        
        # 计算损耗率
        waste_rate = (total_waste / actual_quantity) * 100 if actual_quantity > 0 else 0.0
        
        # 计算实际产出率（扣除损耗后的比例）
        yield_rate = ((actual_quantity - total_waste) / actual_quantity) * 100 if actual_quantity > 0 else 0.0
        
        return {
            'actual_quantity': actual_quantity,
            'total_waste': total_waste,
            'waste_rate': round(waste_rate, 2),
            'yield_rate': round(yield_rate, 2),
            'waste_records': [
                {
                    'waste_number': wr.waste_number,
                    'waste_quantity': wr.waste_quantity,
                    'waste_reason': wr.waste_reason
                }
                for wr in waste_records
            ]
        }
    
    def get_cost_breakdown(self, recipe_id: int, production_quantity: int = 1) -> Dict:
        """获取成本明细"""
        recipe = self.db.query(Recipe).filter(Recipe.id == recipe_id).first()
        if not recipe:
            raise ValueError(f"配方ID {recipe_id} 不存在")
        
        # 计算各项成本
        ingredient_cost = self.calculate_ingredient_cost(recipe_id, production_quantity)
        labor_cost = self.calculate_labor_cost(
            recipe.preparation_time,
            recipe.baking_time,
            production_quantity
        )
        other_cost = self.calculate_other_cost(production_quantity)
        
        total_cost = ingredient_cost + labor_cost + other_cost
        unit_cost = total_cost / production_quantity if production_quantity > 0 else 0.0
        
        # 计算各项成本占比
        ingredient_percentage = (ingredient_cost / total_cost) * 100 if total_cost > 0 else 0.0
        labor_percentage = (labor_cost / total_cost) * 100 if total_cost > 0 else 0.0
        other_percentage = (other_cost / total_cost) * 100 if total_cost > 0 else 0.0
        
        return {
            'recipe_name': recipe.name,
            'production_quantity': production_quantity,
            'cost_breakdown': {
                'ingredient_cost': round(ingredient_cost, 2),
                'ingredient_percentage': round(ingredient_percentage, 2),
                'labor_cost': round(labor_cost, 2),
                'labor_percentage': round(labor_percentage, 2),
                'other_cost': round(other_cost, 2),
                'other_percentage': round(other_percentage, 2)
            },
            'total_cost': round(total_cost, 2),
            'unit_cost': round(unit_cost, 2)
        }
    
    def close(self):
        """关闭数据库会话"""
        self.db.close()
