#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
原料管理服务
"""

from datetime import datetime, date
from typing import List, Optional
from sqlalchemy.orm import Session
from ..models import Ingredient, PurchaseOrder
from ..database import SessionLocal


class IngredientService:
    """原料管理服务类"""
    
    def __init__(self):
        self.db: Session = SessionLocal()
    
    def create_ingredient(self, name: str, unit: str, stock_quantity: float = 0.0,
                          unit_price: float = 0.0, supplier: str = None,
                          description: str = None) -> Ingredient:
        """创建新原料"""
        try:
            # 检查原料是否已存在
            existing = self.db.query(Ingredient).filter(Ingredient.name == name).first()
            if existing:
                raise ValueError(f"原料 '{name}' 已存在")
            
            ingredient = Ingredient(
                name=name,
                unit=unit,
                stock_quantity=stock_quantity,
                unit_price=unit_price,
                supplier=supplier,
                description=description
            )
            
            self.db.add(ingredient)
            self.db.commit()
            self.db.refresh(ingredient)
            return ingredient
        except Exception as e:
            self.db.rollback()
            raise e
    
    def get_ingredient_by_id(self, ingredient_id: int) -> Optional[Ingredient]:
        """根据ID获取原料"""
        return self.db.query(Ingredient).filter(Ingredient.id == ingredient_id).first()
    
    def get_ingredient_by_name(self, name: str) -> Optional[Ingredient]:
        """根据名称获取原料"""
        return self.db.query(Ingredient).filter(Ingredient.name == name).first()
    
    def get_all_ingredients(self) -> List[Ingredient]:
        """获取所有原料"""
        return self.db.query(Ingredient).order_by(Ingredient.created_at.desc()).all()
    
    def get_low_stock_ingredients(self, threshold: float = 10.0) -> List[Ingredient]:
        """获取库存不足的原料"""
        return self.db.query(Ingredient).filter(
            Ingredient.stock_quantity < threshold
        ).order_by(Ingredient.stock_quantity).all()
    
    def update_ingredient(self, ingredient_id: int, **kwargs) -> Optional[Ingredient]:
        """更新原料信息"""
        try:
            ingredient = self.db.query(Ingredient).filter(Ingredient.id == ingredient_id).first()
            if not ingredient:
                return None
            
            # 更新允许的字段
            allowed_fields = ['name', 'unit', 'stock_quantity', 'unit_price', 
                             'supplier', 'description']
            
            for key, value in kwargs.items():
                if key in allowed_fields:
                    setattr(ingredient, key, value)
            
            self.db.commit()
            self.db.refresh(ingredient)
            return ingredient
        except Exception as e:
            self.db.rollback()
            raise e
    
    def update_stock(self, ingredient_id: int, quantity: float, is_add: bool = True) -> Optional[Ingredient]:
        """更新原料库存"""
        try:
            ingredient = self.db.query(Ingredient).filter(Ingredient.id == ingredient_id).first()
            if not ingredient:
                return None
            
            if is_add:
                ingredient.stock_quantity += quantity
            else:
                if ingredient.stock_quantity < quantity:
                    raise ValueError(f"库存不足，当前库存：{ingredient.stock_quantity}")
                ingredient.stock_quantity -= quantity
            
            self.db.commit()
            self.db.refresh(ingredient)
            return ingredient
        except Exception as e:
            self.db.rollback()
            raise e
    
    def delete_ingredient(self, ingredient_id: int) -> bool:
        """删除原料"""
        try:
            ingredient = self.db.query(Ingredient).filter(Ingredient.id == ingredient_id).first()
            if not ingredient:
                return False
            
            self.db.delete(ingredient)
            self.db.commit()
            return True
        except Exception as e:
            self.db.rollback()
            raise e
    
    def create_purchase_order(self, ingredient_id: int, quantity: float, 
                              unit_price: float, purchase_date: date = None,
                              supplier: str = None, notes: str = None) -> PurchaseOrder:
        """创建采购订单"""
        try:
            ingredient = self.db.query(Ingredient).filter(Ingredient.id == ingredient_id).first()
            if not ingredient:
                raise ValueError(f"原料ID {ingredient_id} 不存在")
            
            if purchase_date is None:
                purchase_date = date.today()
            
            # 生成订单号
            order_count = self.db.query(PurchaseOrder).count() + 1
            order_number = f"PO{datetime.now().strftime('%Y%m%d')}{order_count:04d}"
            
            total_price = quantity * unit_price
            
            purchase_order = PurchaseOrder(
                order_number=order_number,
                ingredient_id=ingredient_id,
                quantity=quantity,
                unit_price=unit_price,
                total_price=total_price,
                supplier=supplier or ingredient.supplier,
                purchase_date=purchase_date,
                status='待入库',
                notes=notes
            )
            
            self.db.add(purchase_order)
            self.db.commit()
            self.db.refresh(purchase_order)
            return purchase_order
        except Exception as e:
            self.db.rollback()
            raise e
    
    def receive_purchase_order(self, order_id: int) -> Optional[PurchaseOrder]:
        """入库采购订单"""
        try:
            purchase_order = self.db.query(PurchaseOrder).filter(PurchaseOrder.id == order_id).first()
            if not purchase_order:
                return None
            
            if purchase_order.status == '已入库':
                raise ValueError("该订单已入库")
            
            # 更新原料库存
            self.update_stock(purchase_order.ingredient_id, purchase_order.quantity, is_add=True)
            
            # 更新订单状态
            purchase_order.status = '已入库'
            
            self.db.commit()
            self.db.refresh(purchase_order)
            return purchase_order
        except Exception as e:
            self.db.rollback()
            raise e
    
    def get_purchase_order_by_id(self, order_id: int) -> Optional[PurchaseOrder]:
        """根据ID获取采购订单"""
        return self.db.query(PurchaseOrder).filter(PurchaseOrder.id == order_id).first()
    
    def get_purchase_order_by_number(self, order_number: str) -> Optional[PurchaseOrder]:
        """根据订单号获取采购订单"""
        return self.db.query(PurchaseOrder).filter(PurchaseOrder.order_number == order_number).first()
    
    def get_all_purchase_orders(self) -> List[PurchaseOrder]:
        """获取所有采购订单"""
        return self.db.query(PurchaseOrder).order_by(PurchaseOrder.created_at.desc()).all()
    
    def get_purchase_orders_by_status(self, status: str) -> List[PurchaseOrder]:
        """根据状态获取采购订单"""
        return self.db.query(PurchaseOrder).filter(
            PurchaseOrder.status == status
        ).order_by(PurchaseOrder.created_at.desc()).all()
    
    def close(self):
        """关闭数据库会话"""
        self.db.close()
