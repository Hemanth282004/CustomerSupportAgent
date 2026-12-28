from src.approval_store import get_approval

approval_id = "APR-530043988E1A"

record = get_approval(approval_id)

print("\nCurrent approval record:")
print(record)

if record:
    print("\nExecution status:", record["execution_status"])