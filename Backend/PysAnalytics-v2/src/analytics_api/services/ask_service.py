"""
Main service for the ask API that orchestrates the entire flow.
"""

from typing import Dict, Any
from ..models.booking import AskRequest, AskResponse
from ..core.logging import logger
from ..core.exceptions import AIServiceError
from .ask_llm_service import AskLLMService
from .ask_database_service import AskDatabaseService


class AskService:
    """Main service for ask API functionality."""
    
    def __init__(self):
        """Initialize the ask service."""
        self.llm_service = AskLLMService()
        self.db_service = AskDatabaseService()
    
    def process_question(self, request: AskRequest) -> AskResponse:
        """
        Process a user question and return a natural language response.
        
        Args:
            request: AskRequest containing question and vendor_id
            
        Returns:
            AskResponse with natural language answer
            
        Raises:
            AIServiceError: If processing fails at any step
        """
        try:
            logger.info(f"Processing question for vendor {request.vendor_id}: {request.question[:100]}...")
            
            # Step 1: Generate SQL query from natural language question
            logger.info("Step 1: Generating SQL query from question")
            sql_query = self.llm_service.generate_sql_query(request.question, request.vendor_id)
            
            # Step 2: Validate SQL query for security
            logger.info("Step 2: Validating SQL query for security")
            if not self.llm_service.validate_sql_query(sql_query):
                logger.warning("SQL query failed security validation")
                raise AIServiceError("Generated query failed security validation")
            
            # Step 3: Execute SQL query against database
            logger.info("Step 3: Executing SQL query against database")
            query_results = self.db_service.execute_query(sql_query, request.vendor_id)
            
            # Step 4: Check if query returned results
            if not query_results:
                logger.info("Query returned no results, returning default response")
                return AskResponse(answer="Information not currently available.")
            
            # Step 5: Generate natural language response from query results
            logger.info("Step 5: Generating natural language response from query results")
            natural_response = self.llm_service.generate_natural_response(
                request.question, 
                query_results
            )
            
            logger.info("Question processing completed successfully")
            return AskResponse(answer=natural_response)
            
        except AIServiceError:
            # Re-raise AIServiceError as-is
            raise
        except Exception as e:
            logger.error(f"Unexpected error during question processing: {str(e)}")
            raise AIServiceError(f"Failed to process question: {str(e)}")
    
    def health_check(self) -> Dict[str, Any]:
        """
        Perform health check for the ask service.
        
        Returns:
            Dictionary with health status information
        """
        health_status = {
            "service": "ask",
            "status": "healthy",
            "components": {}
        }
        
        try:
            # Check LLM service
            if self.llm_service._is_ai_available():
                health_status["components"]["llm"] = "available"
            else:
                health_status["components"]["llm"] = "unavailable"
                health_status["status"] = "degraded"
            
            # Check database service
            if self.db_service.test_connection():
                health_status["components"]["database"] = "available"
            else:
                health_status["components"]["database"] = "unavailable"
                health_status["status"] = "unhealthy"
            
            return health_status
            
        except Exception as e:
            logger.error(f"Health check failed: {str(e)}")
            return {
                "service": "ask",
                "status": "unhealthy",
                "error": str(e)
            }
    
    def get_table_schema(self) -> Dict[str, Any]:
        """
        Get the BookingView table schema information.
        
        Returns:
            Dictionary with table schema information
        """
        return self.llm_service.table_schema
