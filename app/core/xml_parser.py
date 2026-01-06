"""
XML Parser Utilities
Parse Tally XML responses
"""
from typing import List, Dict
from lxml import etree
from app.core.logging import logger
from app.core.exceptions import TallyXMLParseError


class TallyXMLParser:
    """Parser for Tally XML responses"""
    
    @staticmethod
    def parse_xml_response(xml_string: str) -> etree.Element:
        """
        Parse XML string to ElementTree
        
        Args:
            xml_string: XML response from Tally
            
        Returns:
            Root element of parsed XML
            
        Raises:
            TallyXMLParseError: If parsing fails
        """
        try:
            return etree.fromstring(xml_string.encode('utf-8'))
        except etree.XMLSyntaxError as e:
            logger.error(f"XML parsing failed: {str(e)}")
            raise TallyXMLParseError(f"Invalid XML: {str(e)}")
    
    @staticmethod
    def extract_field_values(element: etree.Element, field_map: Dict[str, str]) -> Dict:
        """
        Extract field values from XML element
        
        Args:
            element: XML element
            field_map: Mapping of field names to XML tags
            
        Returns:
            Dictionary of field values
        """
        result = {}
        for field_name, xml_tag in field_map.items():
            value_elem = element.find(xml_tag)
            result[field_name] = value_elem.text if value_elem is not None else None
        return result
    
    @staticmethod
    def xml_to_dict_list(xml_string: str, collection_tag: str, field_map: Dict[str, str]) -> List[Dict]:
        """
        Convert XML collection to list of dictionaries
        
        Args:
            xml_string: XML response
            collection_tag: Tag name for collection items
            field_map: Field name to XML tag mapping
            
        Returns:
            List of dictionaries with extracted data
        """
        try:
            root = TallyXMLParser.parse_xml_response(xml_string)
            items = root.findall(f".//{collection_tag}")
            
            result = []
            for item in items:
                data = TallyXMLParser.extract_field_values(item, field_map)
                result.append(data)
            
            return result
        except Exception as e:
            logger.error(f"XML to dict conversion failed: {str(e)}")
            raise TallyXMLParseError(f"Conversion failed: {str(e)}")
