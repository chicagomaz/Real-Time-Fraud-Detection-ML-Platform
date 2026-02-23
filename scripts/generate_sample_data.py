import argparse
import json
import os
from streaming.producers.transaction_generator import TransactionGenerator


def main():
    parser = argparse.ArgumentParser(description="Generate sample transaction data")
    parser.add_argument("--events", type=int, default=10000, help="Number of events")
    parser.add_argument("--output", type=str, default="data/sample_transactions.json")
    parser.add_argument("--fraud-rate", type=float, default=0.02)
    args = parser.parse_args()

    os.makedirs(os.path.dirname(args.output), exist_ok=True)

    generator = TransactionGenerator(fraud_rate=args.fraud_rate)

    transactions = []
    for i in range(args.events):
        txn = generator.generate_transaction()
        transactions.append(txn)

        if (i + 1) % 1000 == 0:
            print(f"Generated {i + 1}/{args.events} transactions...")

    with open(args.output, 'w') as f:
        for txn in transactions:
            f.write(json.dumps(txn) + '\n')

    fraud_count = sum(1 for t in transactions if t['is_fraud'])
    print(f"Done! Generated {args.events} transactions ({fraud_count} fraudulent)")
    print(f"Output: {args.output}")


if __name__ == "__main__":
    main()
