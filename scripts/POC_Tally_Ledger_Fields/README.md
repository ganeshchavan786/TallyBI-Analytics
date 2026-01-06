# POC: Tally Ledger Fields Analysis

## Objective
Tally कडून Ledger request केल्यावर response मध्ये कोणते fields येतात ते analyze करणे.

## Files
1. `1_send_request.py` - Tally ला request पाठवणे
2. `2_capture_response.py` - Response capture करणे आणि save करणे
3. `3_analyze_fields.py` - Response मधून सर्व fields extract करणे
4. `4_field_mapping.md` - Available fields ची list आणि mapping

## Steps
1. Tally सुरू करा
2. `1_send_request.py` run करा
3. Response analyze करा
4. Field mapping document तयार करा

## Expected Output
- Raw XML/CSV response file
- List of all available fields
- Field mapping for database
