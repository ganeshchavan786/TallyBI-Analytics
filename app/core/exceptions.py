"""
Custom Exceptions
Application-specific exception classes
"""


class TallyBIException(Exception):
    """Base exception for TallyBI application"""
    pass


class TallyConnectionError(TallyBIException):
    """Raised when connection to Tally fails"""
    pass


class TallyXMLParseError(TallyBIException):
    """Raised when XML parsing fails"""
    pass


class DatabaseError(TallyBIException):
    """Raised when database operation fails"""
    pass


class SyncError(TallyBIException):
    """Raised when synchronization fails"""
    pass


class ValidationError(TallyBIException):
    """Raised when data validation fails"""
    pass
