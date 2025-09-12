"""
LLM service for generating SQL queries and natural language responses for the ask API.
"""

import json
from typing import Dict, Any, List, Optional
from openai import OpenAI
from ..core.config import settings
from ..core.logging import logger
from ..core.exceptions import AIServiceError


class AskLLMService:
    """LLM service for ask API functionality."""
    
    def __init__(self):
        """Initialize the LLM service."""
        self.client = OpenAI(api_key=settings.openai_api_key) if settings.openai_api_key else None
        self.model = "gpt-4o-mini"
        
        # BookingView table schema
        self.table_schema = {
            "table_name": "BookingView",
            "columns": [
                "CustomerName", "BookedForDate", "PersonCount", "BookingStatus", 
                "OfferCode", "PaymentMode", "BookingAmount", "VendorName", 
                "SlotStartTime", "SlotEndTime", "SubActivity", "SlotAmount", 
                "Layout", "Activity", "Type", "BookingTimeStamp", "blockComments", 
                "WeekNos", "Status"
            ]
        }
    
    def _is_ai_available(self) -> bool:
        """Check if AI service is available."""
        return self.client is not None and settings.openai_api_key is not None
    
    def generate_sql_query(self, question: str, vendor_id: str) -> str:
        """
        Generate a SQL query from a natural language question.
        
        Args:
            question: Natural language question
            vendor_id: Vendor ID to scope the query
            
        Returns:
            Generated SQL query string
            
        Raises:
            AIServiceError: If AI service is not available or query generation fails
        """
        if not self._is_ai_available():
            raise AIServiceError("OpenAI API key not configured or client not available")
        
        try:
            schema_info = json.dumps(self.table_schema, indent=2)
            
            # Determine database type and adjust requirements
            if settings.testing_mode:
                db_type = "SQLite"
                vendor_filter = "vendorName = :vendor_id"
                date_functions = "SQLite date functions (strftime, date, datetime)"
            else:
                db_type = "MySQL"
                vendor_filter = "vendor_id = :vendor_id"
                date_functions = "MySQL date functions (DATE, YEAR, MONTH, DAY)"
            
            prompt = f"""You are a SQL expert. Generate a {db_type} query based on the user's question.

TABLE SCHEMA:
{schema_info}

IMPORTANT REQUIREMENTS:
1. Always include a WHERE clause with {vendor_filter} to scope results to the specific vendor
2. Use parameterized queries with :vendor_id placeholder
3. Only use columns that exist in the schema
4. Return ONLY the SQL query, no explanations or markdown formatting
5. Use proper {db_type} syntax
6. Be specific and efficient with your queries
7. If the question asks for counts, use COUNT()
8. If the question asks for sums, use SUM()
9. If the question asks for averages, use AVG()
10. If the question asks for dates, use {date_functions}

USER QUESTION: {question}
VENDOR ID: {vendor_id}

Generate the SQL query:"""

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{'role': 'user', 'content': prompt}],
                temperature=0.1,
                max_tokens=500
            )
            
            sql_query = response.choices[0].message.content.strip()
            
            # Remove any markdown formatting if present
            if sql_query.startswith('```sql'):
                sql_query = sql_query[6:]
            if sql_query.startswith('```'):
                sql_query = sql_query[3:]
            if sql_query.endswith('```'):
                sql_query = sql_query[:-3]
            
            sql_query = sql_query.strip()
            
            # Validate that the query includes vendor filter
            if settings.testing_mode:
                # For SQLite, check for vendorName filter
                if 'vendorname' not in sql_query.lower():
                    logger.warning(f"Generated query missing vendor filter: {sql_query}")
                    # Add vendor filter if missing
                    if 'WHERE' in sql_query.upper():
                        sql_query = sql_query.replace('WHERE', 'WHERE vendorName = :vendor_id AND')
                    else:
                        sql_query += f" WHERE vendorName = :vendor_id"
            else:
                # For MySQL, check for vendor_id filter
                if ':vendor_id' not in sql_query.lower():
                    logger.warning(f"Generated query missing vendor_id filter: {sql_query}")
                    # Add vendor_id filter if missing
                    if 'WHERE' in sql_query.upper():
                        sql_query = sql_query.replace('WHERE', 'WHERE vendor_id = :vendor_id AND')
                    else:
                        sql_query += f" WHERE vendor_id = :vendor_id"
            
            logger.info(f"Generated SQL query: {sql_query}")
            return sql_query
            
        except Exception as e:
            logger.error(f"SQL query generation failed: {str(e)}")
            raise AIServiceError(f"Failed to generate SQL query: {str(e)}")
    
    def generate_natural_response(self, question: str, query_results: List[Dict[str, Any]]) -> str:
        """
        Generate a natural language response from query results.
        
        Args:
            question: Original user question
            query_results: Results from SQL query execution
            
        Returns:
            Natural language response
            
        Raises:
            AIServiceError: If AI service is not available or response generation fails
        """
        if not self._is_ai_available():
            raise AIServiceError("OpenAI API key not configured or client not available")
        
        try:
            # Format query results for the LLM
            if not query_results:
                return "Information not currently available."
            
            # Limit results to prevent token overflow
            limited_results = query_results[:50]  # Limit to first 50 rows
            results_json = json.dumps(limited_results, indent=2, default=str)
            
            prompt = f"""You are a helpful data analyst. Based on the user's question and the query results, provide a clear, natural language response.

USER QUESTION: {question}

QUERY RESULTS:
{results_json}

INSTRUCTIONS:
1. Provide a clear, conversational answer to the user's question
2. Use the data to support your response with specific numbers and insights
3. If there are multiple rows, summarize the key findings
4. Be helpful and informative
5. Keep the response concise but comprehensive
6. Use business-friendly language
7. If the data shows trends or patterns, mention them
8. Format numbers appropriately (e.g., currency, percentages, dates)
9. Keep your response precise and short - do not exceed 20 words

Generate your response:"""

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{'role': 'user', 'content': prompt}],
                temperature=0.3,
                max_tokens=800
            )
            
            natural_response = response.choices[0].message.content.strip()
            logger.info(f"Generated natural response: {natural_response[:100]}...")
            return natural_response
            
        except Exception as e:
            logger.error(f"Natural response generation failed: {str(e)}")
            raise AIServiceError(f"Failed to generate natural response: {str(e)}")
    
    def validate_sql_query(self, sql_query: str) -> bool:
        """
        Basic validation of SQL query for security.
        
        Args:
            sql_query: SQL query to validate
            
        Returns:
            True if query appears safe, False otherwise
        """
        # Convert to lowercase for checking
        query_lower = sql_query.lower()
        
        # Dangerous operations to block
        dangerous_keywords = [
            'drop', 'delete', 'update', 'insert', 'alter', 'create', 'truncate',
            'exec', 'execute', 'sp_', 'xp_', '--', '/*', '*/', 'union', 'script'
        ]
        
        for keyword in dangerous_keywords:
            if keyword in query_lower:
                logger.warning(f"Potentially dangerous SQL keyword detected: {keyword}")
                return False
        
        # Must contain vendor filter
        if settings.testing_mode:
            # For SQLite, check for vendorName filter
            if 'vendorname' not in query_lower:
                logger.warning("SQL query missing vendor filter")
                return False
        else:
            # For MySQL, check for vendor_id filter
            if ':vendor_id' not in query_lower:
                logger.warning("SQL query missing vendor_id filter")
                return False
        
        return True
