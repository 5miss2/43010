#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
生产计划管理服务
"""

from datetime import datetime, date
from typing import List, Optional
from sqlalchemy.orm import Session
from ..models import ProductionPlan, Recipe
from ..database import SessionLocal


class ProductionService:
    """生产计划管理服务类"""
    
    def __init__(self):
        self.db: Session = SessionLocal()
    
    def create_production_plan(self, recipe_id: int, plan_quantity: int,
                                plan_date: date = None, notes: str = None) -> ProductionPlan:
        """创建生产计划"""
        try:
            # 检查配方是否存在
            recipe = self.db.query(Recipe).filter(Recipe.id == recipe_id).first()
            if not recipe:
                raise ValueError(f"配方ID {recipe_id} 不存在")
            
            if plan_date is None:
                plan_date = date.today()
            
            # 生成计划号
            plan_count = self.db.query(ProductionPlan).count() + 1
            plan_number = f"PP{datetime.now().strftime('%Y%m%d')}{plan_count:04d}"
            
            production_plan = ProductionPlan(
                plan_number=plan_number,
                recipe_id=recipe_id,
                plan_quantity=plan_quantity,
                plan_date=plan_date,
                status='待生产',
                notes=notes
            )
            
            self.db.add(production_plan)
            self.db.commit()
            self.db.refresh(production_plan)
            return production_plan
        except Exception as e:
            self.db.rollback()
            raise e
    
    def get_production_plan_by_id(self, plan_id: int) -> Optional[ProductionPlan]:
        """根据ID获取生产计划"""
        return self.db.query(ProductionPlan).filter(ProductionPlan.id == plan_id).first()
    
    def get_production_plan_by_number(self, plan_number: str) -> Optional[ProductionPlan]:
        """根据计划号获取生产计划"""
        return self.db.query(ProductionPlan).filter(ProductionPlan.plan_number == plan_number).first()
    
    def get_all_production_plans(self) -> List[ProductionPlan]:
        """获取所有生产计划"""
        return self.db.query(ProductionPlan).order_by(ProductionPlan.created_at.desc()).all()
    
    def get_production_plans_by_status(self, status: str) -> List[ProductionPlan]:
        """根据状态获取生产计划"""
        return self.db.query(ProductionPlan).filter(
            ProductionPlan.status == status
        ).order_by(ProductionPlan.created_at.desc()).all()
    
    def get_production_plans_by_date(self, plan_date: date) -> List[ProductionPlan]:
        """根据日期获取生产计划"""
        return self.db.query(ProductionPlan).filter(
            ProductionPlan.plan_date == plan_date
        ).order_by(ProductionPlan.created_at.desc()).all()
    
    def update_production_plan(self, plan_id: int, **kwargs) -> Optional[ProductionPlan]:
        """更新生产计划"""
        try:
            production_plan = self.db.query(ProductionPlan).filter(ProductionPlan.id == plan_id).first()
            if not production_plan:
                return None
            
            # 更新允许的字段
            allowed_fields = ['recipe_id', 'plan_quantity', 'plan_date', 'status', 'notes']
            
            for key, value in kwargs.items():
                if key in allowed_fields:
                    setattr(production_plan, key, value)
            
            self.db.commit()
            self.db.refresh(production_plan)
            return production_plan
        except Exception as e:
            self.db.rollback()
            raise e
    
    def start_production(self, plan_id: int) -> Optional[ProductionPlan]:
        """开始生产"""
        try:
            production_plan = self.db.query(ProductionPlan).filter(ProductionPlan.id == plan_id).first()
            if not production_plan:
                return None
            
            if production_plan.status != '待生产':
                raise ValueError(f"生产计划状态为 '{production_plan.status}'，无法开始生产")
            
            production_plan.status = '生产中'
            
            self.db.commit()
            self.db.refresh(production_plan)
            return production_plan
        except Exception as e:
            self.db.rollback()
            raise e
    
    def complete_production(self, plan_id: int) -> Optional[ProductionPlan]:
        """完成生产"""
        try:
            production_plan = self.db.query(ProductionPlan).filter(ProductionPlan.id == plan_id).first()
            if not production_plan:
                return None
            
            if production_plan.status != '生产中':
                raise ValueError(f"生产计划状态为 '{production_plan.status}'，无法完成生产")
            
            production_plan.status = '已完成'
            
            self.db.commit()
            self.db.refresh(production_plan)
            return production_plan
        except Exception as e:
            self.db.rollback()
            raise e
    
    def delete_production_plan(self, plan_id: int) -> bool:
        """删除生产计划"""
        try:
            production_plan = self.db.query(ProductionPlan).filter(ProductionPlan.id == plan_id).first()
            if not production_plan:
                return False
            
            # 只有待生产状态的计划可以删除
            if production_plan.status != '待生产':
                raise ValueError(f"生产计划状态为 '{production_plan.status}'，无法删除")
            
            self.db.delete(production_plan)
            self.db.commit()
            return True
        except Exception as e:
            self.db.rollback()
            raise e
    
    def close(self):
        """关闭数据库会话"""
        self.db.close()
