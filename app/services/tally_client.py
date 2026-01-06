"""
Tally XML Client
Handles communication with Tally XML Server
"""
import httpx
from typing import Optional, Dict, List
from app.config import settings
from app.core.logging import logger
from app.core.exceptions import TallyConnectionError


class TallyClient:
    """Client for Tally XML Server communication"""
    
    def __init__(self, server: str = None, port: int = None):
        self.server = server or settings.TALLY_SERVER
        self.port = port or settings.TALLY_PORT
        self.timeout = settings.TALLY_TIMEOUT
        self.base_url = f"http://{self.server}:{self.port}"
    
    async def send_request(self, xml_payload: str) -> str:
        """
        Send XML request to Tally and get response
        
        Args:
            xml_payload: TDL XML request string
            
        Returns:
            XML response from Tally
            
        Raises:
            TallyConnectionError: If connection fails
        """
        try:
            # Encode to UTF-16 as Tally expects
            content = xml_payload.encode('utf-16')
            
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    self.base_url,
                    content=content,
                    headers={
                        'Content-Type': 'text/xml; charset=utf-16',
                        'Content-Length': str(len(content))
                    }
                )
                
                response.raise_for_status()
                
                # Tally responds in UTF-16
                return response.content.decode('utf-16')
                
        except httpx.ConnectError as e:
            logger.error(f"Failed to connect to Tally: {str(e)}")
            raise TallyConnectionError(
                f"Cannot connect to Tally at {self.base_url}. "
                "Ensure Tally is running and XML Server is enabled."
            )
        except httpx.TimeoutException as e:
            logger.error(f"Tally request timeout: {str(e)}")
            raise TallyConnectionError("Tally request timed out")
        except Exception as e:
            logger.error(f"Tally request failed: {str(e)}")
            raise TallyConnectionError(f"Tally request failed: {str(e)}")
    
    async def test_connection(self) -> bool:
        """Test if Tally is accessible"""
        try:
            async with httpx.AsyncClient(timeout=5) as client:
                response = await client.get(self.base_url)
                return response.status_code == 200
        except:
            return False
    
    async def get_company_info(self, company: Optional[str] = None) -> Dict:
        """
        Get company information from Tally
        
        Returns:
            Dictionary with company name, books from date, etc.
        """
        # If no company specified, try to get all companies and pick first one
        if not company:
            company_filter = '$$IsSysNameNotEqual:""'  # Get all companies
        else:
            company_filter = f'$$IsEqual:"{company}":$Name'
        
        xml_request = f"""<?xml version="1.0" encoding="utf-8"?>
<ENVELOPE>
    <HEADER>
        <VERSION>1</VERSION>
        <TALLYREQUEST>Export</TALLYREQUEST>
        <TYPE>Data</TYPE>
        <ID>CompanyInfo</ID>
    </HEADER>
    <BODY>
        <DESC>
            <STATICVARIABLES>
                <SVEXPORTFORMAT>ASCII (Comma Delimited)</SVEXPORTFORMAT>
            </STATICVARIABLES>
            <TDL>
                <TDLMESSAGE>
                    <REPORT NAME="CompanyInfo">
                        <FORMS>CompanyForm</FORMS>
                    </REPORT>
                    <FORM NAME="CompanyForm">
                        <PARTS>CompanyPart</PARTS>
                    </FORM>
                    <PART NAME="CompanyPart">
                        <LINES>CompanyLine</LINES>
                        <REPEAT>CompanyLine : Company</REPEAT>
                    </PART>
                    <LINE NAME="CompanyLine">
                        <FIELDS>FldName,FldBooksFrom,FldAltMst,FldAltVch</FIELDS>
                    </LINE>
                    <FIELD NAME="FldName">
                        <SET>$Name</SET>
                    </FIELD>
                    <FIELD NAME="FldBooksFrom">
                        <SET>$BooksFrom</SET>
                    </FIELD>
                    <FIELD NAME="FldAltMst">
                        <SET>$AltMstId</SET>
                    </FIELD>
                    <FIELD NAME="FldAltVch">
                        <SET>$AltVchId</SET>
                    </FIELD>
                    <COLLECTION NAME="Company">
                        <TYPE>Company</TYPE>
                        <FILTER>FilterCompany</FILTER>
                    </COLLECTION>
                    <SYSTEM TYPE="Formulae" NAME="FilterCompany">{company_filter}</SYSTEM>
                </TDLMESSAGE>
            </TDL>
        </DESC>
    </BODY>
</ENVELOPE>"""
        
        try:
            response = await self.send_request(xml_request)
            
            if not response or response.strip() == '':
                if company:
                    raise TallyConnectionError(f"Company '{company}' is not open in Tally")
                else:
                    raise TallyConnectionError("No company is open in Tally")
            
            # Parse CSV response
            parts = response.replace('"', '').strip().split(',')
            
            if len(parts) >= 4:
                return {
                    'name': parts[0],
                    'books_from': parts[1],
                    'alter_id_master': int(parts[2]) if parts[2].isdigit() else 0,
                    'alter_id_transaction': int(parts[3]) if parts[3].isdigit() else 0
                }
            else:
                raise TallyConnectionError("Invalid response from Tally")
                
        except TallyConnectionError:
            raise
        except Exception as e:
            logger.error(f"Failed to get company info: {str(e)}")
            raise TallyConnectionError(f"Failed to get company info: {str(e)}")
    
    async def fetch_data(self, tdl_xml: str) -> str:
        """
        Fetch data from Tally using TDL XML
        
        Args:
            tdl_xml: Complete TDL XML request
            
        Returns:
            Raw response from Tally
        """
        return await self.send_request(tdl_xml)
