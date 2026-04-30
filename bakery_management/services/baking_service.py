#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
烘焙记录管理服务
"""

from datetime import datetime, date, timedelta
from typing import List, Optional, Dict, Tuple
from sqlalchemy import func
from sqlalchemy.orm import Session
from ..models import BakingRecord, ProductionPlan, WasteRecord, FinishedProduct
from ..database import SessionLocal


class BakingService:
    """烘焙记录管理服务类"""
    
    VALID_STATUSES = ['进行中', '已完成', '已取消']
    
    def __init__(self):
        self.db: Session = SessionLocal()
    
    def create_baking_record(self, production_plan_id: int, actual_quantity: int,
                              baking_start_time: datetime = None, operator: str = None,
                              notes: str = None) -> BakingRecord:
        """创建烘焙记录
        
        增强的验证逻辑：
        1. 实际数量必须大于0
        2. 验证生产计划是否存在且状态正确
        3. 时间验证
        """
        try:
            # 验证实际数量
            if actual_quantity <= 0:
                raise ValueError("实际烘焙数量必须大于0")
            
            # 检查生产计划是否存在
            production_plan = self.db.query(ProductionPlan).filter(
                ProductionPlan.id == production_plan_id
            ).first()
            if not production_plan:
                raise ValueError(f"生产计划ID {production_plan_id} 不存在")
            
            # 验证生产计划状态
            if production_plan.status != '生产中':
                raise ValueError(f"生产计划状态为 '{production_plan.status}'，必须是'生产中'才能创建烘焙记录")
            
            # 时间验证
            if baking_start_time is None:
                baking_start_time = datetime.now()
            
            # 生成记录号
            today = datetime.now().strftime('%Y%m%d')
            today_count = self.db.query(BakingRecord).filter(
                func.strftime('%Y%m%d', BakingRecord.created_at) == today
            ).count() + 1
            record_number = f"BR{today}{today_count:04d}"
            
            baking_record = BakingRecord(
                record_number=record_number,
                production_plan_id=production_plan_id,
                actual_quantity=actual_quantity,
                baking_start_time=baking_start_time,
                operator=operator,
                status='进行中',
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
        """完成烘焙
        
        增强的验证逻辑：
        1. 验证记录状态必须是'进行中'
        2. 结束时间不能早于开始时间
        """
        try:
            baking_record = self.db.query(BakingRecord).filter(BakingRecord.id == record_id).first()
            if not baking_record:
                return None
            
            # 验证状态
            if baking_record.status == '已完成':
                raise ValueError("该烘焙记录已完成")
            if baking_record.status == '已取消':
                raise ValueError("该烘焙记录已取消，无法完成")
            
            # 时间验证
            if baking_end_time is None:
                baking_end_time = datetime.now()
            
            if baking_end_time < baking_record.baking_start_time:
                raise ValueError("烘焙结束时间不能早于开始时间")
            
            baking_record.baking_end_time = baking_end_time
            baking_record.status = '已完成'
            
            self.db.commit()
            self.db.refresh(baking_record)
            return baking_record
        except Exception as e:
            self.db.rollback()
            raise e
    
    def cancel_baking(self, record_id: int, cancel_reason: str = None) -> Optional[BakingRecord]:
        """取消烘焙
        
        新增功能：
        1. 验证记录状态
        2. 记录取消原因
        """
        try:
            baking_record = self.db.query(BakingRecord).filter(BakingRecord.id == record_id).first()
            if not baking_record:
                return None
            
            # 验证状态
            if baking_record.status == '已完成':
                raise ValueError("该烘焙记录已完成，无法取消")
            if baking_record.status == '已取消':
                raise ValueError("该烘焙记录已取消")
            
            # 检查是否有关联数据
            waste_count = self.db.query(WasteRecord).filter(
                WasteRecord.baking_record_id == record_id
            ).count()
            
            product_count = self.db.query(FinishedProduct).filter(
                FinishedProduct.baking_record_id == record_id
            ).count()
            
            if waste_count > 0 or product_count > 0:
                raise ValueError("该烘焙记录已有损耗或成品记录，无法取消")
            
            baking_record.status = '已取消'
            if cancel_reason:
                baking_record.notes = (baking_record.notes or '') + f"\n取消原因: {cancel_reason}"
            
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
    
    def get_baking_records_by_status(self, status: str) -> List[BakingRecord]:
        """根据状态获取烘焙记录
        
        新增功能：获取指定状态的烘焙记录
        """
        if status not in self.VALID_STATUSES:
            raise ValueError(f"无效的状态值，有效值为: {self.VALID_STATUSES}")
        
        return self.db.query(BakingRecord).filter(
            BakingRecord.status == status
        ).order_by(BakingRecord.created_at.desc()).all()
    
    def get_in_progress_records(self) -> List[BakingRecord]:
        """获取进行中的烘焙记录"""
        return self.get_baking_records_by_status('进行中')
    
    def get_completed_records(self) -> List[BakingRecord]:
        """获取已完成的烘焙记录"""
        return self.get_baking_records_by_status('已完成')
    
    def get_cancelled_records(self) -> List[BakingRecord]:
        """获取已取消的烘焙记录"""
        return self.get_baking_records_by_status('已取消')
    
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
    
    def get_baking_records_by_operator(self, operator: str) -> List[BakingRecord]:
        """根据操作人员获取烘焙记录
        
        新增功能
        """
        return self.db.query(BakingRecord).filter(
            BakingRecord.operator == operator
        ).order_by(BakingRecord.created_at.desc()).all()
    
    def update_baking_record(self, record_id: int, **kwargs) -> Optional[BakingRecord]:
        """更新烘焙记录
        
        增强的验证逻辑：
        1. 已完成的记录不能修改关键信息
        """
        try:
            baking_record = self.db.query(BakingRecord).filter(BakingRecord.id == record_id).first()
            if not baking_record:
                return None
            
            # 已完成的记录不能修改关键信息
            if baking_record.status == '已完成':
                # 已完成的记录只能修改notes
                allowed_fields = ['notes']
            else:
                # 进行中的记录可以修改更多字段
                allowed_fields = ['actual_quantity', 'baking_start_time', 
                                 'baking_end_time', 'operator', 'status', 'notes']
            
            for key, value in kwargs.items():
                if key in allowed_fields:
                    # 验证状态值
                    if key == 'status' and value not in self.VALID_STATUSES:
                        raise ValueError(f"无效的状态值，有效值为: {self.VALID_STATUSES}")
                    
                    # 验证数量
                    if key == 'actual_quantity' and value <= 0:
                        raise ValueError("实际烘焙数量必须大于0")
                    
                    # 验证时间
                    if key == 'baking_end_time' and baking_record.baking_start_time:
                        if value < baking_record.baking_start_time:
                            raise ValueError("烘焙结束时间不能早于开始时间")
                    
                    setattr(baking_record, key, value)
            
            self.db.commit()
            self.db.refresh(baking_record)
            return baking_record
        except Exception as e:
            self.db.rollback()
            raise e
    
    def delete_baking_record(self, record_id: int, force: bool = False) -> Tuple[bool, str]:
        """删除烘焙记录
        
        新增功能：
        1. 检查关联数据
        2. 支持强制删除（级联删除关联数据）
        """
        try:
            baking_record = self.db.query(BakingRecord).filter(BakingRecord.id == record_id).first()
            if not baking_record:
                return False, "记录不存在"
            
            # 检查关联数据
            waste_count = self.db.query(WasteRecord).filter(
                WasteRecord.baking_record_id == record_id
            ).count()
            
            product_count = self.db.query(FinishedProduct).filter(
                FinishedProduct.baking_record_id == record_id
            ).count()
            
            if waste_count > 0 or product_count > 0:
                if not force:
                    return False, f"该记录有关联数据（损耗: {waste_count}条, 成品: {product_count}条），无法删除。使用force=True强制删除。"
                else:
                    # 强制删除，先删除关联数据
                    self.db.query(WasteRecord).filter(
                        WasteRecord.baking_record_id == record_id
                    ).delete()
                    
                    self.db.query(FinishedProduct).filter(
                        FinishedProduct.baking_record_id == record_id
                    ).delete()
            
            self.db.delete(baking_record)
            self.db.commit()
            return True, "删除成功"
        except Exception as e:
            self.db.rollback()
            raise e
    
    # ==================== 损耗记录管理 ====================
    
    def create_waste_record(self, baking_record_id: int, waste_quantity: int,
                            waste_reason: str, waste_date: date = None,
                            notes: str = None) -> WasteRecord:
        """创建损耗记录
        
        增强的验证逻辑：
        1. 损耗数量必须大于0
        2. 总损耗数量不能超过实际烘焙数量
        3. 验证烘焙记录状态
        """
        try:
            # 验证损耗数量
            if waste_quantity <= 0:
                raise ValueError("损耗数量必须大于0")
            
            # 检查烘焙记录是否存在
            baking_record = self.db.query(BakingRecord).filter(
                BakingRecord.id == baking_record_id
            ).first()
            if not baking_record:
                raise ValueError(f"烘焙记录ID {baking_record_id} 不存在")
            
            # 验证烘焙记录状态
            if baking_record.status == '已取消':
                raise ValueError("该烘焙记录已取消，无法登记损耗")
            
            # 计算已有损耗数量
            existing_waste = self.db.query(WasteRecord).filter(
                WasteRecord.baking_record_id == baking_record_id
            ).all()
            
            total_existing_waste = sum(wr.waste_quantity for wr in existing_waste)
            
            # 验证总损耗不能超过实际烘焙数量
            if (total_existing_waste + waste_quantity) > baking_record.actual_quantity:
                remaining = baking_record.actual_quantity - total_existing_waste
                raise ValueError(f"损耗数量超过剩余可损耗数量（剩余: {remaining}）")
            
            if waste_date is None:
                waste_date = date.today()
            
            # 生成损耗号
            today = datetime.now().strftime('%Y%m%d')
            today_count = self.db.query(WasteRecord).filter(
                func.strftime('%Y%m%d', WasteRecord.created_at) == today
            ).count() + 1
            waste_number = f"WR{today}{today_count:04d}"
            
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
    
    def get_waste_records_by_reason(self, reason_keyword: str) -> List[WasteRecord]:
        """根据原因关键词获取损耗记录
        
        新增功能
        """
        return self.db.query(WasteRecord).filter(
            WasteRecord.waste_reason.like(f'%{reason_keyword}%')
        ).order_by(WasteRecord.created_at.desc()).all()
    
    def update_waste_record(self, waste_id: int, **kwargs) -> Optional[WasteRecord]:
        """更新损耗记录
        
        新增功能
        """
        try:
            waste_record = self.db.query(WasteRecord).filter(WasteRecord.id == waste_id).first()
            if not waste_record:
                return None
            
            # 允许更新的字段
            allowed_fields = ['waste_quantity', 'waste_reason', 'waste_date', 'notes']
            
            for key, value in kwargs.items():
                if key in allowed_fields:
                    # 验证数量
                    if key == 'waste_quantity':
                        if value <= 0:
                            raise ValueError("损耗数量必须大于0")
                        
                        # 验证更新后的数量不会超过总允许量
                        baking_record = self.db.query(BakingRecord).filter(
                            BakingRecord.id == waste_record.baking_record_id
                        ).first()
                        
                        if baking_record:
                            existing_waste = self.db.query(WasteRecord).filter(
                                WasteRecord.baking_record_id == waste_record.baking_record_id,
                                WasteRecord.id != waste_id
                            ).all()
                            
                            total_existing_waste = sum(wr.waste_quantity for wr in existing_waste)
                            
                            if (total_existing_waste + value) > baking_record.actual_quantity:
                                raise ValueError(f"损耗数量超过剩余可损耗数量")
                    
                    setattr(waste_record, key, value)
            
            self.db.commit()
            self.db.refresh(waste_record)
            return waste_record
        except Exception as e:
            self.db.rollback()
            raise e
    
    def delete_waste_record(self, waste_id: int) -> Tuple[bool, str]:
        """删除损耗记录
        
        新增功能
        """
        try:
            waste_record = self.db.query(WasteRecord).filter(WasteRecord.id == waste_id).first()
            if not waste_record:
                return False, "记录不存在"
            
            self.db.delete(waste_record)
            self.db.commit()
            return True, "删除成功"
        except Exception as e:
            self.db.rollback()
            raise e
    
    # ==================== 统计功能 ====================
    
    def get_baking_statistics(self, start_date: date = None, end_date: date = None) -> Dict:
        """获取烘焙统计信息
        
        新增功能：
        统计指定时间段内的烘焙数据
        """
        try:
            query = self.db.query(BakingRecord)
            
            if start_date:
                query = query.filter(
                    BakingRecord.baking_start_time >= datetime.combine(start_date, datetime.min.time())
                )
            
            if end_date:
                query = query.filter(
                    BakingRecord.baking_start_time <= datetime.combine(end_date, datetime.max.time())
                )
            
            records = query.all()
            
            # 统计数据
            total_records = len(records)
            total_quantity = sum(r.actual_quantity for r in records)
            
            # 按状态统计
            in_progress = sum(1 for r in records if r.status == '进行中')
            completed = sum(1 for r in records if r.status == '已完成')
            cancelled = sum(1 for r in records if r.status == '已取消')
            
            # 计算平均烘焙时间（仅已完成的）
            completed_records = [r for r in records if r.status == '已完成' and r.baking_end_time]
            if completed_records:
                total_time = sum(
                    (r.baking_end_time - r.baking_start_time).total_seconds() / 60
                    for r in completed_records
                )
                avg_baking_time = total_time / len(completed_records)
            else:
                avg_baking_time = 0
            
            # 统计损耗
            waste_query = self.db.query(WasteRecord)
            if start_date:
                waste_query = waste_query.filter(WasteRecord.waste_date >= start_date)
            if end_date:
                waste_query = waste_query.filter(WasteRecord.waste_date <= end_date)
            
            waste_records = waste_query.all()
            total_waste_quantity = sum(wr.waste_quantity for wr in waste_records)
            
            # 计算损耗率
            if total_quantity > 0:
                waste_rate = (total_waste_quantity / total_quantity) * 100
            else:
                waste_rate = 0
            
            # 按原因统计损耗
            reason_stats = {}
            for wr in waste_records:
                if wr.waste_reason not in reason_stats:
                    reason_stats[wr.waste_reason] = {'count': 0, 'quantity': 0}
                reason_stats[wr.waste_reason]['count'] += 1
                reason_stats[wr.waste_reason]['quantity'] += wr.waste_quantity
            
            return {
                'period': {
                    'start_date': start_date,
                    'end_date': end_date
                },
                'summary': {
                    'total_records': total_records,
                    'total_quantity': total_quantity,
                    'total_waste_quantity': total_waste_quantity,
                    'waste_rate': round(waste_rate, 2),
                    'avg_baking_time_minutes': round(avg_baking_time, 2)
                },
                'status_breakdown': {
                    'in_progress': in_progress,
                    'completed': completed,
                    'cancelled': cancelled
                },
                'waste_by_reason': reason_stats
            }
        except Exception as e:
            raise e
    
    def get_baking_record_detail(self, record_id: int) -> Optional[Dict]:
        """获取烘焙记录详细信息（包含关联数据）
        
        新增功能：
        获取烘焙记录的完整详情，包括损耗记录和成品记录
        """
        baking_record = self.get_baking_record_by_id(record_id)
        if not baking_record:
            return None
        
        # 获取损耗记录
        waste_records = self.get_waste_records_by_baking_record(record_id)
        total_waste = sum(wr.waste_quantity for wr in waste_records)
        
        # 获取成品记录
        finished_products = self.db.query(FinishedProduct).filter(
            FinishedProduct.baking_record_id == record_id
        ).all()
        
        # 计算可用数量（实际数量 - 损耗 - 已入库）
        total_finished = sum(fp.quantity for fp in finished_products)
        available_quantity = baking_record.actual_quantity - total_waste - total_finished
        
        # 计算损耗率
        waste_rate = (total_waste / baking_record.actual_quantity) * 100 if baking_record.actual_quantity > 0 else 0
        
        # 计算烘焙时间
        baking_duration = None
        if baking_record.baking_end_time and baking_record.baking_start_time:
            baking_duration = (baking_record.baking_end_time - baking_record.baking_start_time).total_seconds() / 60
        
        return {
            'id': baking_record.id,
            'record_number': baking_record.record_number,
            'production_plan_id': baking_record.production_plan_id,
            'actual_quantity': baking_record.actual_quantity,
            'baking_start_time': baking_record.baking_start_time,
            'baking_end_time': baking_record.baking_end_time,
            'baking_duration_minutes': round(baking_duration, 2) if baking_duration else None,
            'operator': baking_record.operator,
            'status': baking_record.status,
            'notes': baking_record.notes,
            'total_waste': total_waste,
            'waste_rate': round(waste_rate, 2),
            'total_finished': total_finished,
            'available_quantity': available_quantity,
            'waste_records': [
                {
                    'id': wr.id,
                    'waste_number': wr.waste_number,
                    'waste_quantity': wr.waste_quantity,
                    'waste_reason': wr.waste_reason,
                    'waste_date': wr.waste_date,
                    'notes': wr.notes
                }
                for wr in waste_records
            ],
            'finished_products': [
                {
                    'id': fp.id,
                    'product_number': fp.product_number,
                    'quantity': fp.quantity,
                    'stock_quantity': fp.stock_quantity,
                    'unit_price': fp.unit_price,
                    'status': fp.status
                }
                for fp in finished_products
            ]
        }
    
    def close(self):
        """关闭数据库会话"""
        self.db.close()
