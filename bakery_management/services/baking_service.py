#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
烘焙记录管理服务
"""

from datetime import datetime, date
from typing import List, Optional
from sqlalchemy.orm import Session
from ..models import BakingRecord, ProductionPlan, WasteRecord, FinishedProduct
from ..database import SessionLocal


class BakingService:
    """烘焙记录管理服务类"""
    
    def __init__(self):
        self.db: Session = SessionLocal()
    
    def create_baking_record(self, production_plan_id: int, actual_quantity: int,
                              baking_start_time: datetime = None, operator: str = None,
                              notes: str = None) -> BakingRecord:
        """创建烘焙记录"""
        try:
            # 检查生产计划是否存在
            production_plan = self.db.query(ProductionPlan).filter(
                ProductionPlan.id == production_plan_id
            ).first()
            if not production_plan:
                raise ValueError(f"生产计划ID {production_plan_id} 不存在")
            
            if baking_start_time is None:
                baking_start_time = datetime.now()
            
            # 生成记录号
            record_count = self.db.query(BakingRecord).count() + 1
            record_number = f"BR{datetime.now().strftime('%Y%m%d')}{record_count:04d}"
            
            baking_record = BakingRecord(
                record_number=record_number,
                production_plan_id=production_plan_id,
                actual_quantity=actual_quantity,
                baking_start_time=baking_start_time,
                operator=operator,
                notes=notes
            )
            
            self.db.add(baking_record)
            self.db.commit()
            self.db.refresh(baking_record)
            return baking_record
        except Exception as e:
            self.db.rollback()
            raise e
    
    def finish_baking(self, record_id: int, baking_end_time: datetime = None) -> Optional[BakingRecord]:
        """完成烘焙"""
        try:
            baking_record = self.db.query(BakingRecord).filter(BakingRecord.id == record_id).first()
            if not baking_record:
                return None
            
            if baking_record.baking_end_time is not None:
                raise ValueError("该烘焙记录已完成")
            
            if baking_end_time is None:
                baking_end_time = datetime.now()
            
            baking_record.baking_end_time = baking_end_time
            
            self.db.commit()
            self.db.refresh(baking_record)
            return baking_record
        except Exception as e:
            self.db.rollback()
            raise e
    
    def get_baking_record_by_id(self, record_id: int) -> Optional[BakingRecord]:
        """根据ID获取烘焙记录"""
        return self.db.query(BakingRecord).filter(BakingRecord.id == record_id).first()
    
    def get_baking_record_by_number(self, record_number: str) -> Optional[BakingRecord]:
        """根据记录号获取烘焙记录"""
        return self.db.query(BakingRecord).filter(BakingRecord.record_number == record_number).first()
    
    def get_all_baking_records(self) -> List[BakingRecord]:
        """获取所有烘焙记录"""
        return self.db.query(BakingRecord).order_by(BakingRecord.created_at.desc()).all()
    
    def get_baking_records_by_production_plan(self, plan_id: int) -> List[BakingRecord]:
        """根据生产计划获取烘焙记录"""
        return self.db.query(BakingRecord).filter(
            BakingRecord.production_plan_id == plan_id
        ).order_by(BakingRecord.created_at.desc()).all()
    
    def get_baking_records_by_date(self, record_date: date) -> List[BakingRecord]:
        """根据日期获取烘焙记录"""
        return self.db.query(BakingRecord).filter(
            BakingRecord.baking_start_time >= datetime.combine(record_date, datetime.min.time()),
            BakingRecord.baking_start_time <= datetime.combine(record_date, datetime.max.time())
        ).order_by(BakingRecord.created_at.desc()).all()
    
    def update_baking_record(self, record_id: int, **kwargs) -> Optional[BakingRecord]:
        """更新烘焙记录"""
        try:
            baking_record = self.db.query(BakingRecord).filter(BakingRecord.id == record_id).first()
            if not baking_record:
                return None
            
            # 更新允许的字段
            allowed_fields = ['actual_quantity', 'baking_start_time', 
                             'baking_end_time', 'operator', 'notes']
            
            for key, value in kwargs.items():
                if key in allowed_fields:
                    setattr(baking_record, key, value)
            
            self.db.commit()
            self.db.refresh(baking_record)
            return baking_record
        except Exception as e:
            self.db.rollback()
            raise e
    
    def create_waste_record(self, baking_record_id: int, waste_quantity: int,
                            waste_reason: str, waste_date: date = None,
                            notes: str = None) -> WasteRecord:
        """创建损耗记录"""
        try:
            # 检查烘焙记录是否存在
            baking_record = self.db.query(BakingRecord).filter(
                BakingRecord.id == baking_record_id
            ).first()
            if not baking_record:
                raise ValueError(f"烘焙记录ID {baking_record_id} 不存在")
            
            if waste_date is None:
                waste_date = date.today()
            
            # 生成损耗号
            waste_count = self.db.query(WasteRecord).count() + 1
            waste_number = f"WR{datetime.now().strftime('%Y%m%d')}{waste_count:04d}"
            
            waste_record = WasteRecord(
                waste_number=waste_number,
                baking_record_id=baking_record_id,
                waste_quantity=waste_quantity,
                waste_reason=waste_reason,
                waste_date=waste_date,
                notes=notes
            )
            
            self.db.add(waste_record)
            self.db.commit()
            self.db.refresh(waste_record)
            return waste_record
        except Exception as e:
            self.db.rollback()
            raise e
    
    def get_waste_record_by_id(self, waste_id: int) -> Optional[WasteRecord]:
        """根据ID获取损耗记录"""
        return self.db.query(WasteRecord).filter(WasteRecord.id == waste_id).first()
    
    def get_waste_record_by_number(self, waste_number: str) -> Optional[WasteRecord]:
        """根据损耗号获取损耗记录"""
        return self.db.query(WasteRecord).filter(WasteRecord.waste_number == waste_number).first()
    
    def get_all_waste_records(self) -> List[WasteRecord]:
        """获取所有损耗记录"""
        return self.db.query(WasteRecord).order_by(WasteRecord.created_at.desc()).all()
    
    def get_waste_records_by_baking_record(self, baking_record_id: int) -> List[WasteRecord]:
        """根据烘焙记录获取损耗记录"""
        return self.db.query(WasteRecord).filter(
            WasteRecord.baking_record_id == baking_record_id
        ).order_by(WasteRecord.created_at.desc()).all()
    
    def get_waste_records_by_date(self, waste_date: date) -> List[WasteRecord]:
        """根据日期获取损耗记录"""
        return self.db.query(WasteRecord).filter(
            WasteRecord.waste_date == waste_date
        ).order_by(WasteRecord.created_at.desc()).all()
    
    def close(self):
        """关闭数据库会话"""
        self.db.close()
