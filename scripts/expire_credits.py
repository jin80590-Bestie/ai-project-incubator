import json
from datetime import datetime, timedelta

def expire_credits(ledger_file: str = 'ledger.json', expiration_days: int = 45):
    """
    Reads the credit ledger, expires old credits, and saves the updated ledger.
    """
    try:
        with open(ledger_file, 'r') as f:
            ledger_data = json.load(f)
    except FileNotFoundError:
        print(f"Ledger file {ledger_file} not found. Creating a new one.")
        ledger_data = {"credits": []}

    updated_credits = []
    current_time = datetime.now()
    
    print(f"Processing {len(ledger_data['credits'])} credits for expiration...")

    for credit in ledger_data.get('credits', []):
        issue_date_str = credit.get('issue_date')
        if not issue_date_str:
            print(f"Warning: Credit {credit.get('id')} has no issue_date. Skipping expiration check.")
            updated_credits.append(credit)
            continue

        try:
            issue_date = datetime.fromisoformat(issue_date_str)
            if current_time - issue_date > timedelta(days=expiration_days) and credit.get('status') == 'pending':
                credit['status'] = 'expired'
                credit['expiration_date'] = current_time.isoformat()
                print(f"Credit {credit.get('id')} expired.")
            updated_credits.append(credit)
        except ValueError:
            print(f"Error: Invalid issue_date format for credit {credit.get('id')}: {issue_date_str}. Skipping expiration check.")
            updated_credits.append(credit)

    ledger_data['credits'] = updated_credits

    with open(ledger_file, 'w') as f:
        json.dump(ledger_data, f, indent=2)
    
    print(f"Ledger updated. {len([c for c in updated_credits if c.get('status') == 'expired'])} credits expired.")

if __name__ == '__main__':
    # Example usage:
    # To run this, you might first create a dummy ledger.json
    # For initial testing, let's create a dummy ledger if it doesn't exist
    sample_ledger_data = {
        "credits": [
            {"id": "c1", "partner_wallet": "0xabc...", "amount": 10, "issue_date": "2026-03-01T10:00:00", "status": "pending"},
            {"id": "c2", "partner_wallet": "0xdef...", "amount": 5, "issue_date": "2026-03-20T12:00:00", "status": "pending"},
            {"id": "c3", "partner_wallet": "0xghi...", "amount": 20, "issue_date": "2026-01-15T08:00:00", "status": "pending"},
            {"id": "c4", "partner_wallet": "0xjkl...", "amount": 12, "issue_date": "2026-03-22T14:30:00", "status": "redeemed"},
        ]
    }
    try:
        with open('ledger.json', 'x') as f:
            json.dump(sample_ledger_data, f, indent=2)
            print("Created sample ledger.json for testing.")
    except FileExistsError:
        print("ledger.json already exists. Using existing file.")
    
    expire_credits('ledger.json', 45)
