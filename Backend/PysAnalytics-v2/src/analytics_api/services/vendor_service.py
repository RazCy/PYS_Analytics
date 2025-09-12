"""
Vendor service for retrieving vendor information from the database.
"""

from typing import List, Optional, Dict, Any
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.exc import SQLAlchemyError

from ..core.exceptions import AIServiceError, ValidationError
from ..core.logging import logger
from ..core.config import settings
from ..models.database import VendorBranchMapping, VendorDetails
from ..models.booking import VendorInfo, VendorResponse


class VendorService:
    """Service for vendor information retrieval."""
    
    def __init__(self):
        self.engine = self._create_engine()
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
    
    def _create_engine(self):
        """Create database engine."""
        try:
            if settings.database_url:
                database_url = settings.database_url
            else:
                database_url = (
                    f"mysql+pymysql://{settings.database_user}:{settings.database_password}"
                    f"@{settings.database_host}:{settings.database_port}/{settings.database_name}"
                )
            
            engine = create_engine(database_url, pool_pre_ping=True, pool_recycle=300)
            logger.info("Vendor service database engine created successfully")
            return engine
            
        except Exception as e:
            logger.error(f"Failed to create vendor service database engine: {str(e)}")
            raise AIServiceError(f"Database connection failed: {str(e)}")
    
    def get_db_session(self) -> Session:
        """Get database session."""
        return self.SessionLocal()
    
    def get_vendors_by_user_id(self, vendor_user_id: str) -> VendorResponse:
        """
        Get vendor information by vendor user ID.
        
        Args:
            vendor_user_id: The vendor user ID to search for
            
        Returns:
            VendorResponse object with vendor information
            
        Raises:
            ValidationError: If vendor_user_id is invalid
            AIServiceError: If database operation fails
        """
        if not vendor_user_id or not isinstance(vendor_user_id, str):
            raise ValidationError("Vendor user ID is required and must be a string")
        
        try:
            with self.get_db_session() as db:
                # Execute the SQL query using raw SQL for better performance
                # Join vendorUserDetails to get vendorUserId from mobile column
                query = text("""
                    SELECT vbm.vendorBranchId as vendorId, vd.vendorName 
                    FROM vendorBranchMapping vbm
                    INNER JOIN vendorDetails vd ON vbm.vendorBranchId = vd.vendorId
                    INNER JOIN vendorUserDetails vud ON vbm.vendorUserId = vud.vendorUserId
                    WHERE vud.mobile = :mobile_number
                """)
                
                # Log the query and parameters
                logger.info(f"Executing vendor query for mobile number: {vendor_user_id}")
                logger.info(f"SQL Query: {query}")
                logger.info(f"Query parameters: {{'mobile_number': '{vendor_user_id}'}}")
                
                result = db.execute(query, {"mobile_number": vendor_user_id})
                rows = result.fetchall()
                
                # Log raw results from database
                logger.info(f"Raw database results count: {len(rows)}")
                for i, row in enumerate(rows):
                    logger.info(f"Row {i+1}: vendorId={row.vendorId} (type: {type(row.vendorId)}), vendorName={row.vendorName} (type: {type(row.vendorName)})")
                
                # Convert results to VendorInfo objects
                vendors = []
                for row in rows:
                    vendor = VendorInfo(
                        vendor_id=str(row.vendorId),
                        vendor_name=str(row.vendorName)
                    )
                    vendors.append(vendor)
                    logger.info(f"Created VendorInfo: {vendor.dict()}")
                
                logger.info(f"Retrieved {len(vendors)} vendors for user ID: {vendor_user_id}")
                
                return VendorResponse(vendors=vendors)
                
        except SQLAlchemyError as e:
            logger.error(f"Database error while retrieving vendors: {str(e)}")
            raise AIServiceError(f"Failed to retrieve vendor information: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error while retrieving vendors: {str(e)}")
            raise AIServiceError(f"Failed to retrieve vendor information: {str(e)}")
    
    def get_vendor_by_id(self, vendor_id: str) -> Optional[VendorInfo]:
        """
        Get vendor information by vendor ID.
        
        Args:
            vendor_id: The vendor ID to search for
            
        Returns:
            VendorInfo object if found, None otherwise
            
        Raises:
            ValidationError: If vendor_id is invalid
            AIServiceError: If database operation fails
        """
        if not vendor_id or not isinstance(vendor_id, str):
            raise ValidationError("Vendor ID is required and must be a string")
        
        try:
            with self.get_db_session() as db:
                vendor = db.query(VendorDetails).filter(
                    VendorDetails.vendorId == vendor_id
                ).first()
                
                if vendor:
                    return VendorInfo(
                        vendor_id=str(vendor.vendorId),
                        vendor_name=str(vendor.vendorName)
                    )
                
                logger.info(f"Vendor not found for ID: {vendor_id}")
                return None
                
        except SQLAlchemyError as e:
            logger.error(f"Database error while retrieving vendor by ID: {str(e)}")
            raise AIServiceError(f"Failed to retrieve vendor information: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error while retrieving vendor by ID: {str(e)}")
            raise AIServiceError(f"Failed to retrieve vendor information: {str(e)}")
    
    def get_all_vendors(self) -> VendorResponse:
        """
        Get all vendors from the database.
        
        Returns:
            VendorResponse object with all vendor information
            
        Raises:
            AIServiceError: If database operation fails
        """
        try:
            with self.get_db_session() as db:
                vendors_data = db.query(VendorDetails).all()
                
                vendors = []
                for vendor_data in vendors_data:
                    vendor = VendorInfo(
                        vendor_id=str(vendor_data.vendorId),
                        vendor_name=str(vendor_data.vendorName)
                    )
                    vendors.append(vendor)
                
                logger.info(f"Retrieved {len(vendors)} total vendors")
                
                return VendorResponse(vendors=vendors)
                
        except SQLAlchemyError as e:
            logger.error(f"Database error while retrieving all vendors: {str(e)}")
            raise AIServiceError(f"Failed to retrieve vendor information: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error while retrieving all vendors: {str(e)}")
            raise AIServiceError(f"Failed to retrieve vendor information: {str(e)}")
    
    def debug_vendor_tables(self, vendor_user_id: str) -> Dict[str, Any]:
        """
        Debug method to check what data exists in vendor tables.
        
        Args:
            vendor_user_id: The vendor user ID to debug
            
        Returns:
            Dictionary with debug information
        """
        try:
            with self.get_db_session() as db:
                debug_info = {}
                
                # Check vendorUserDetails table first
                logger.info(f"Debugging vendor tables for mobile number: {vendor_user_id}")
                
                # Check vendorUserDetails table for this mobile number
                user_details_query = text("""
                    SELECT vendorUserId, mobile 
                    FROM vendorUserDetails 
                    WHERE mobile = :mobile_number
                """)
                user_details_result = db.execute(user_details_query, {"mobile_number": vendor_user_id})
                user_details_rows = user_details_result.fetchall()
                
                debug_info['vendor_user_details'] = []
                for row in user_details_rows:
                    debug_info['vendor_user_details'].append({
                        'vendorUserId': str(row.vendorUserId),
                        'mobile': str(row.mobile)
                    })
                
                logger.info(f"Found {len(user_details_rows)} vendor user details for mobile {vendor_user_id}")
                for i, row in enumerate(user_details_rows):
                    logger.info(f"User Detail {i+1}: vendorUserId={row.vendorUserId}, mobile={row.mobile}")
                
                # Check all vendorBranchMapping entries for the found vendorUserIds
                if user_details_rows:
                    vendor_user_ids = [str(row.vendorUserId) for row in user_details_rows]
                    vendor_user_ids_str = "', '".join(vendor_user_ids)
                    
                    mapping_query = text(f"""
                        SELECT vendorBranchId, vendorUserId 
                        FROM vendorBranchMapping 
                        WHERE vendorUserId IN ('{vendor_user_ids_str}')
                    """)
                    mapping_result = db.execute(mapping_query)
                    mapping_rows = mapping_result.fetchall()
                else:
                    mapping_rows = []
                
                debug_info['vendor_branch_mappings'] = []
                for row in mapping_rows:
                    debug_info['vendor_branch_mappings'].append({
                        'vendorBranchId': str(row.vendorBranchId),
                        'vendorUserId': str(row.vendorUserId)
                    })
                
                logger.info(f"Found {len(mapping_rows)} vendor branch mappings for vendor user IDs")
                for i, row in enumerate(mapping_rows):
                    logger.info(f"Mapping {i+1}: vendorBranchId={row.vendorBranchId}, vendorUserId={row.vendorUserId}")
                
                # Check vendorDetails table for the mapped vendor IDs
                if mapping_rows:
                    vendor_ids = [str(row.vendorBranchId) for row in mapping_rows]
                    vendor_ids_str = "', '".join(vendor_ids)
                    
                    details_query = text(f"""
                        SELECT vendorId, vendorName 
                        FROM vendorDetails 
                        WHERE vendorId IN ('{vendor_ids_str}')
                    """)
                    details_result = db.execute(details_query)
                    details_rows = details_result.fetchall()
                    
                    debug_info['vendor_details'] = []
                    for row in details_rows:
                        debug_info['vendor_details'].append({
                            'vendorId': str(row.vendorId),
                            'vendorName': str(row.vendorName)
                        })
                    
                    logger.info(f"Found {len(details_rows)} vendor details for mapped vendor IDs")
                    for i, row in enumerate(details_rows):
                        logger.info(f"Detail {i+1}: vendorId={row.vendorId}, vendorName={row.vendorName}")
                else:
                    debug_info['vendor_details'] = []
                    logger.info("No vendor branch mappings found, so no vendor details to check")
                
                # Check if there are any vendorDetails at all
                all_vendors_query = text("SELECT COUNT(*) as count FROM vendorDetails")
                all_vendors_result = db.execute(all_vendors_query)
                all_vendors_count = all_vendors_result.fetchone().count
                
                debug_info['total_vendor_details_count'] = all_vendors_count
                logger.info(f"Total vendor details in database: {all_vendors_count}")
                
                return debug_info
                
        except Exception as e:
            logger.error(f"Debug query failed: {str(e)}")
            return {"error": str(e)}
