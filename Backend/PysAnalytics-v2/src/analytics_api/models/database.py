"""
Database models for authentication and user management.
"""

from datetime import datetime
from typing import Optional
from sqlalchemy import Column, Integer, BigInteger, String, DateTime, Boolean, Text, Index
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func

Base = declarative_base()


class MobAppToken(Base):
    """Model for mobile app tokens stored in mobAppTokens table."""
    
    __tablename__ = 'mobAppTokens'
    
    tokenId = Column(String(255), primary_key=True, index=True)
    userId = Column(BigInteger, nullable=False, index=True)
    userName = Column(String(255), nullable=True)
    mobToken = Column(String(1000), unique=True, nullable=False, index=True)
    createdTime = Column(DateTime, nullable=False, index=True)
    expiryTime = Column(DateTime, nullable=False, index=True)
    notificationId = Column(String(255), nullable=True)
    
    # Indexes for better performance
    __table_args__ = (
        Index('idx_user_token', 'userId', 'mobToken'),
        Index('idx_token_expiry', 'mobToken', 'expiryTime'),
        Index('idx_user_expiry', 'userId', 'expiryTime'),
    )
    
    def __repr__(self):
        return f"<MobAppToken(tokenId={self.tokenId}, userId={self.userId}, userName={self.userName})>"
    
    def is_expired(self) -> bool:
        """Check if the token is expired."""
        return datetime.utcnow() > self.expiryTime
    
    def is_valid(self) -> bool:
        """Check if the token is valid (not expired)."""
        return not self.is_expired()


class User(Base):
    """Model for user information."""
    
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String(100), unique=True, nullable=False, index=True)
    username = Column(String(200), nullable=False)
    email = Column(String(255), nullable=True, index=True)
    phone = Column(String(20), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=func.now(), nullable=False)
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now(), nullable=False)
    
    # Additional user metadata
    extra_data = Column(Text, nullable=True)  # JSON string for additional data
    
    def __repr__(self):
        return f"<User(id={self.id}, user_id={self.user_id}, username={self.username})>"


class AuditLog(Base):
    """Model for audit logging of authentication events."""
    
    __tablename__ = 'audit_logs'
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String(100), nullable=False, index=True)
    token_id = Column(Integer, nullable=True)
    action = Column(String(100), nullable=False)  # login, logout, token_validation, etc.
    status = Column(String(50), nullable=False)  # success, failure, error
    ip_address = Column(String(45), nullable=True)
    user_agent = Column(Text, nullable=True)
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=func.now(), nullable=False)
    
    # Additional context
    extra_data = Column(Text, nullable=True)  # JSON string for additional context
    
    def __repr__(self):
        return f"<AuditLog(id={self.id}, user_id={self.user_id}, action={self.action}, status={self.status})>"


class VendorBranchMapping(Base):
    """Model for vendor branch mapping table."""
    
    __tablename__ = 'vendorBranchMapping'
    
    vendorBranchId = Column(String(255), primary_key=True, index=True)
    vendorUserId = Column(String(255), nullable=False, index=True)
    
    def __repr__(self):
        return f"<VendorBranchMapping(vendorBranchId={self.vendorBranchId}, vendorUserId={self.vendorUserId})>"


class VendorDetails(Base):
    """Model for vendor details table."""
    
    __tablename__ = 'vendorDetails'
    
    vendorId = Column(String(255), primary_key=True, index=True)
    vendorName = Column(String(255), nullable=False)
    
    def __repr__(self):
        return f"<VendorDetails(vendorId={self.vendorId}, vendorName={self.vendorName})>"


class VendorUserDetails(Base):
    """Model for vendor user details table."""
    
    __tablename__ = 'vendorUserDetails'
    
    vendorUserId = Column(String(255), primary_key=True, index=True)
    mobile = Column(String(20), nullable=False, index=True)
    
    def __repr__(self):
        return f"<VendorUserDetails(vendorUserId={self.vendorUserId}, mobile={self.mobile})>"