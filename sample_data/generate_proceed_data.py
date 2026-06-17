import random
import os

# Sample data pools
report_types = [
    "GET_V2_SELLER_PERFORMANCE_REPORT",
    "GET_FLAT_FILE_OPEN_LISTINGS_DATA",
    "GET_AMAZON_FULFILLED_SHIPMENTS_DATA_GENERAL",
    "GET_FBA_FULFILLMENT_INVENTORY_RECEIPTS_DATA",
    "GET_MERCHANT_LISTINGS_ALL_DATA"
]

account_ids = [
    "ACC12345",
    "ACC98765",
    "ACC55555",
    "ACC11111",
    "ACC99999"
]

marketplace_ids = [
    "ATVPDKIKX0DER", # US
    "A1PA6795UKMFR9", # DE
    "A1RKKUPIHCS9HS", # ES
    "A13V1IB3VIYZZH", # FR
    "A1F83G8C2ARO7P"  # UK
]

def generate_data(num_lines=20):
    output_file = os.path.join(os.path.dirname(__file__), "proceed.txt")
    
    with open(output_file, "w") as f:
        for _ in range(num_lines):
            report_type = random.choice(report_types)
            account_id = random.choice(account_ids)
            marketplace_id = random.choice(marketplace_ids)
            
            line = f"{report_type}_{account_id}_{marketplace_id}\n"
            f.write(line)
            
    print(f"Successfully generated {num_lines} lines of data in {output_file}")

if __name__ == "__main__":
    # Generate 50 sample lines
    generate_data(50)
