#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
数据库模型定义
"""

from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, Text, ForeignKey, Date
from sqlalchemy.orm import relationship
from .database import Base


class Ingredient(Base):
    """原料模型"""
    __tablename__ = 'ingredients'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False, unique=True)
    unit = Column(String(20), nullable=False)  # 单位：如克、千克、毫升、升等
    stock_quantity = Column(Float, default=0.0)  # 库存数量
    unit_price = Column(Float, default=0.0)  # 单价
    supplier = Column(String(100), nullable=True)  # 供应商
    description = Column(Text, nullable=True)  # 描述
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    # 关系
    recipe_ingredients = relationship('RecipeIngredient', back_populates='ingredient')
    purchase_orders = relationship('PurchaseOrder', back_populates='ingredient')
    
    def __repr__(self):
        return f"<Ingredient(name='{self.name}', stock={self.stock_quantity}{self.unit})>"


class Recipe(Base):
    """配方模型"""
    __tablename__ = 'recipes'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False, unique=True)
    description = Column(Text, nullable=True)  # 描述
    preparation_time = Column(Integer, default=0)  # 准备时间（分钟）
    baking_time = Column(Integer, default=0)  # 烘焙时间（分钟）
    servings = Column(Integer, default=1)  # 份数
    difficulty = Column(String(20), default='中等')  # 难度：简单、中等、困难
    instructions = Column(Text, nullable=True)  # 制作步骤
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    # 关系
    recipe_ingredients = relationship('RecipeIngredient', back_populates='recipe', cascade='all, delete-orphan')
    production_plans = relationship('ProductionPlan', back_populates='recipe')
    
    def __repr__(self):
        return f"<Recipe(name='{self.name}')>"


class RecipeIngredient(Base):
    """配方原料关联模型"""
    __tablename__ = 'recipe_ingredients'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    recipe_id = Column(Integer, ForeignKey('recipes.id'), nullable=False)
    ingredient_id = Column(Integer, ForeignKey('ingredients.id'), nullable=False)
    quantity = Column(Float, nullable=False)  # 用量
    
    # 关系
    recipe = relationship('Recipe', back_populates='recipe_ingredients')
    ingredient = relationship('Ingredient', back_populates='recipe_ingredients')
    
    def __repr__(self):
        return f"<RecipeIngredient(recipe_id={self.recipe_id}, ingredient_id={self.ingredient_id})>"


class PurchaseOrder(Base):
    """采购订单模型"""
    __tablename__ = 'purchase_orders'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    order_number = Column(String(50), unique=True, nullable=False)  # 订单号
    ingredient_id = Column(Integer, ForeignKey('ingredients.id'), nullable=False)
    quantity = Column(Float, nullable=False)  # 采购数量
    unit_price = Column(Float, nullable=False)  # 单价
    total_price = Column(Float, nullable=False)  # 总价
    supplier = Column(String(100), nullable=True)  # 供应商
    purchase_date = Column(Date, nullable=False)  # 采购日期
    status = Column(String(20), default='待入库')  # 状态：待入库、已入库
    notes = Column(Text, nullable=True)  # 备注
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    # 关系
    ingredient = relationship('Ingredient', back_populates='purchase_orders')
    
    def __repr__(self):
        return f"<PurchaseOrder(order_number='{self.order_number}')>"


class ProductionPlan(Base):
    """生产计划模型"""
    __tablename__ = 'production_plans'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    plan_number = Column(String(50), unique=True, nullable=False)  # 计划号
    recipe_id = Column(Integer, ForeignKey('recipes.id'), nullable=False)
    plan_quantity = Column(Integer, nullable=False)  # 计划数量
    plan_date = Column(Date, nullable=False)  # 计划日期
    status = Column(String(20), default='待生产')  # 状态：待生产、生产中、已完成
    notes = Column(Text, nullable=True)  # 备注
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    # 关系
    recipe = relationship('Recipe', back_populates='production_plans')
    baking_records = relationship('BakingRecord', back_populates='production_plan')
    
    def __repr__(self):
        return f"<ProductionPlan(plan_number='{self.plan_number}')>"


class BakingRecord(Base):
    """烘焙记录模型"""
    __tablename__ = 'baking_records'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    record_number = Column(String(50), unique=True, nullable=False)  # 记录号
    production_plan_id = Column(Integer, ForeignKey('production_plans.id'), nullable=False)
    actual_quantity = Column(Integer, nullable=False)  # 实际烘焙数量
    baking_start_time = Column(DateTime, nullable=False)  # 烘焙开始时间
    baking_end_time = Column(DateTime, nullable=True)  # 烘焙结束时间
    operator = Column(String(50), nullable=True)  # 操作人员
    status = Column(String(20), default='进行中')  # 状态：进行中、已完成、已取消
    notes = Column(Text, nullable=True)  # 备注
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    # 关系
    production_plan = relationship('ProductionPlan', back_populates='baking_records')
    waste_records = relationship('WasteRecord', back_populates='baking_record')
    finished_products = relationship('FinishedProduct', back_populates='baking_record')
    
    def __repr__(self):
        return f"<BakingRecord(record_number='{self.record_number}')>"


class WasteRecord(Base):
    """损耗登记模型"""
    __tablename__ = 'waste_records'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    waste_number = Column(String(50), unique=True, nullable=False)  # 损耗号
    baking_record_id = Column(Integer, ForeignKey('baking_records.id'), nullable=False)
    waste_quantity = Column(Integer, nullable=False)  # 损耗数量
    waste_reason = Column(String(200), nullable=False)  # 损耗原因
    waste_date = Column(Date, nullable=False)  # 损耗日期
    notes = Column(Text, nullable=True)  # 备注
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    # 关系
    baking_record = relationship('BakingRecord', back_populates='waste_records')
    
    def __repr__(self):
        return f"<WasteRecord(waste_number='{self.waste_number}')>"


class FinishedProduct(Base):
    """成品入库模型"""
    __tablename__ = 'finished_products'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    product_number = Column(String(50), unique=True, nullable=False)  # 产品号
    baking_record_id = Column(Integer, ForeignKey('baking_records.id'), nullable=False)
    quantity = Column(Integer, nullable=False)  # 入库数量
    stock_quantity = Column(Integer, default=0)  # 库存数量
    unit_price = Column(Float, default=0.0)  # 单价（用于销售）
    storage_location = Column(String(100), nullable=True)  # 存储位置
    production_date = Column(Date, nullable=False)  # 生产日期
    expiry_date = Column(Date, nullable=True)  # 保质期
    status = Column(String(20), default='在库')  # 状态：在库、已销售、已过期
    notes = Column(Text, nullable=True)  # 备注
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    # 关系
    baking_record = relationship('BakingRecord', back_populates='finished_products')
    
    def __repr__(self):
        return f"<FinishedProduct(product_number='{self.product_number}')>"


class CostCalculation(Base):
    """成本核算模型"""
    __tablename__ = 'cost_calculations'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    calculation_number = Column(String(50), unique=True, nullable=False)  # 核算号
    recipe_id = Column(Integer, ForeignKey('recipes.id'), nullable=False)
    production_quantity = Column(Integer, nullable=False)  # 生产数量
    ingredient_cost = Column(Float, default=0.0)  # 原料成本
    labor_cost = Column(Float, default=0.0)  # 人工成本
    other_cost = Column(Float, default=0.0)  # 其他成本（水电、包装等）
    total_cost = Column(Float, default=0.0)  # 总成本
    unit_cost = Column(Float, default=0.0)  # 单位成本
    calculation_date = Column(Date, nullable=False)  # 核算日期
    notes = Column(Text, nullable=True)  # 备注
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    def __repr__(self):
        return f"<CostCalculation(calculation_number='{self.calculation_number}')>"
