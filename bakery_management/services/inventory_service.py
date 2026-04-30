#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
成品入库管理服务
"""

from datetime import datetime, date, timedelta
from typing import List, Optional
from sqlalchemy.orm import Session
from ..models import FinishedProduct, BakingRecord
from ..database import SessionLocal


class InventoryService:
    """成品入库管理服务类"""
    
    def __init__(self):
        self.db: Session = SessionLocal()
    
    def create_finished_product(self, baking_record_id: int, quantity: int,
                                unit_price: float = 0.0, storage_location: str = None,
                                production_date: date = None, expiry_days: int = 3,
                                notes: str = None) -> FinishedProduct:
        """创建成品入库记录"""
        try:
            # 检查烘焙记录是否存在
            baking_record = self.db.query(BakingRecord).filter(
                BakingRecord.id == baking_record_id
            ).first()
            if not baking_record:
                raise ValueError(f"烘焙记录ID {baking_record_id} 不存在")
            
            if production_date is None:
                production_date = date.today()
            
            # 计算保质期
            expiry_date = production_date + timedelta(days=expiry_days)
            
            # 生成产品号
            product_count = self.db.query(FinishedProduct).count() + 1
            product_number = f"FP{datetime.now().strftime('%Y%m%d')}{product_count:04d}"
            
            finished_product = FinishedProduct(
                product_number=product_number,
                baking_record_id=baking_record_id,
                quantity=quantity,
                stock_quantity=quantity,
                unit_price=unit_price,
                storage_location=storage_location,
                production_date=production_date,
                expiry_date=expiry_date,
                status='在库',
                notes=notes
            )
            
            self.db.add(finished_product)
            self.db.commit()
            self.db.refresh(finished_product)
            return finished_product
        except Exception as e:
            self.db.rollback()
            raise e
    
    def get_finished_product_by_id(self, product_id: int) -> Optional[FinishedProduct]:
        """根据ID获取成品"""
        return self.db.query(FinishedProduct).filter(FinishedProduct.id == product_id).first()
    
    def get_finished_product_by_number(self, product_number: str) -> Optional[FinishedProduct]:
        """根据产品号获取成品"""
        return self.db.query(FinishedProduct).filter(FinishedProduct.product_number == product_number).first()
    
    def get_all_finished_products(self) -> List[FinishedProduct]:
        """获取所有成品"""
        return self.db.query(FinishedProduct).order_by(FinishedProduct.created_at.desc()).all()
    
    def get_finished_products_by_status(self, status: str) -> List[FinishedProduct]:
        """根据状态获取成品"""
        return self.db.query(FinishedProduct).filter(
            FinishedProduct.status == status
        ).order_by(FinishedProduct.created_at.desc()).all()
    
    def get_finished_products_by_baking_record(self, baking_record_id: int) -> List[FinishedProduct]:
        """根据烘焙记录获取成品"""
        return self.db.query(FinishedProduct).filter(
            FinishedProduct.baking_record_id == baking_record_id
        ).order_by(FinishedProduct.created_at.desc()).all()
    
    def get_expiring_products(self, days: int = 2) -> List[FinishedProduct]:
        """获取即将过期的成品"""
        today = date.today()
        expiry_cutoff = today + timedelta(days=days)
        
        return self.db.query(FinishedProduct).filter(
            FinishedProduct.status == '在库',
            FinishedProduct.expiry_date <= expiry_cutoff,
            FinishedProduct.expiry_date >= today
        ).order_by(FinishedProduct.expiry_date).all()
    
    def get_expired_products(self) -> List[FinishedProduct]:
        """获取已过期的成品"""
        today = date.today()
        
        return self.db.query(FinishedProduct).filter(
            FinishedProduct.status == '在库',
            FinishedProduct.expiry_date < today
        ).order_by(FinishedProduct.expiry_date).all()
    
    def update_stock(self, product_id: int, quantity: int, is_sale: bool = True) -> Optional[FinishedProduct]:
        """更新成品库存（销售或退货）"""
        try:
            finished_product = self.db.query(FinishedProduct).filter(FinishedProduct.id == product_id).first()
            if not finished_product:
                return None
            
            if is_sale:
                if finished_product.stock_quantity < quantity:
                    raise ValueError(f"库存不足，当前库存：{finished_product.stock_quantity}")
                finished_product.stock_quantity -= quantity
                
                # 如果库存为0，更新状态为已销售
                if finished_product.stock_quantity == 0:
                    finished_product.status = '已销售'
            else:
                finished_product.stock_quantity += quantity
                if finished_product.status == '已销售':
                    finished_product.status = '在库'
            
            self.db.commit()
            self.db.refresh(finished_product)
            return finished_product
        except Exception as e:
            self.db.rollback()
            raise e
    
    def mark_as_expired(self, product_id: int) -> Optional[FinishedProduct]:
        """标记为已过期"""
        try:
            finished_product = self.db.query(FinishedProduct).filter(FinishedProduct.id == product_id).first()
            if not finished_product:
                return None
            
            if finished_product.status != '在库':
                raise ValueError(f"产品状态为 '{finished_product.status}'，无法标记为过期")
            
            finished_product.status = '已过期'
            
            self.db.commit()
            self.db.refresh(finished_product)
            return finished_product
        except Exception as e:
            self.db.rollback()
            raise e
    
    def update_finished_product(self, product_id: int, **kwargs) -> Optional[FinishedProduct]:
        """更新成品信息"""
        try:
            finished_product = self.db.query(FinishedProduct).filter(FinishedProduct.id == product_id).first()
            if not finished_product:
                return None
            
            # 更新允许的字段
            allowed_fields = ['quantity', 'stock_quantity', 'unit_price', 
                             'storage_location', 'production_date', 'expiry_date', 
                             'status', 'notes']
            
            for key, value in kwargs.items():
                if key in allowed_fields:
                    setattr(finished_product, key, value)
            
            self.db.commit()
            self.db.refresh(finished_product)
            return finished_product
        except Exception as e:
            self.db.rollback()
            raise e
    
    def delete_finished_product(self, product_id: int) -> bool:
        """删除成品记录"""
        try:
            finished_product = self.db.query(FinishedProduct).filter(FinishedProduct.id == product_id).first()
            if not finished_product:
                return False
            
            self.db.delete(finished_product)
            self.db.commit()
            return True
        except Exception as e:
            self.db.rollback()
            raise e
    
    def close(self):
        """关闭数据库会话"""
        self.db.close()
