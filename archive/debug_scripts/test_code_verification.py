"""
Verify if code files have our updates
"""
import re

print("=" * 80)
print("CODE VERIFICATION TEST")
print("=" * 80)

# Test 1: TDL Generator
print("\n1. Checking TDL Generator...")
with open('app/core/tdl_generator.py', 'r', encoding='utf-8') as f:
    tdl_content = f.read()
    if '$$SysName:XML' in tdl_content:
        print("   ✅ TDL Format: XML (CORRECT)")
    elif '$$SysName:CSV' in tdl_content:
        print("   ❌ TDL Format: CSV (WRONG - needs XML)")
    else:
        print("   ⚠️ TDL Format: NOT FOUND")

# Test 2: Parser
print("\n2. Checking Parser...")
with open('app/core/tally_parser.py', 'r', encoding='utf-8') as f:
    parser_content = f.read()
    if 're.findall(pattern, response, re.DOTALL)' in parser_content:
        print("   ✅ Parser: Using re.findall() (CORRECT)")
    else:
        print("   ❌ Parser: Using old line-by-line logic (WRONG)")

# Test 3: Sync Service Debug Logs
print("\n3. Checking Sync Service...")
with open('app/services/tally_sync_service.py', 'r', encoding='utf-8') as f:
    sync_content = f.read()
    if 'DETAILED DEBUG MODE' in sync_content:
        print("   ✅ Debug Logs: Added (CORRECT)")
    else:
        print("   ❌ Debug Logs: Missing (WRONG)")
    
    if 'TDL Format: XML (CORRECT)' in sync_content:
        print("   ✅ TDL Format Check: Added")
    else:
        print("   ❌ TDL Format Check: Missing")

# Test 4: Logging
print("\n4. Checking Logging Configuration...")
with open('app/core/logging.py', 'r', encoding='utf-8') as f:
    log_content = f.read()
    if 'RotatingFileHandler' in log_content:
        print("   ✅ Rotating File Handler: Added (CORRECT)")
    else:
        print("   ❌ Rotating File Handler: Missing")

print("\n" + "=" * 80)
print("SUMMARY")
print("=" * 80)

# Count issues
issues = []
if '$$SysName:CSV' in tdl_content or '$$SysName:XML' not in tdl_content:
    issues.append("TDL Generator needs XML format")
if 're.findall(pattern, response, re.DOTALL)' not in parser_content:
    issues.append("Parser needs re.findall() method")
if 'DETAILED DEBUG MODE' not in sync_content:
    issues.append("Sync Service needs debug logs")

if issues:
    print("\n❌ ISSUES FOUND:")
    for i, issue in enumerate(issues, 1):
        print(f"   {i}. {issue}")
    print("\n⚠️ Code files need updates!")
else:
    print("\n✅ ALL CODE FILES HAVE CORRECT UPDATES!")
    print("\n🔍 If sync still shows 619, the issue is:")
    print("   - Server not reloading updated code")
    print("   - Python cache not cleared properly")
    print("\nSolution:")
    print("   1. Stop server completely")
    print("   2. Delete all __pycache__ folders")
    print("   3. Start server fresh (without --reload)")

print("=" * 80)
