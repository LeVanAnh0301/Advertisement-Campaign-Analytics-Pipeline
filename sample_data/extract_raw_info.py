import os
import csv
import boto3

# Bucket name - change if needed
BUCKET_NAME = "ads-analytics-dev-raw"

def extract_raw_info():
    s3_client = boto3.client('s3')
    paginator = s3_client.get_paginator('list_objects_v2')
    
    unique_folders = set()
    results = []

    print(f"Scanning bucket: {BUCKET_NAME} ...")
    
    try:
        pages = paginator.paginate(Bucket=BUCKET_NAME, Prefix='sp/')
        for page in pages:
            if 'Contents' not in page:
                continue
                
            for obj in page['Contents']:
                key = obj['Key']
                # key format: sp/{account_id}/{marketplace_id}/{report_type}/{stat_date}/{file_name}
                parts = key.split('/')
                
                # Check if it matches the expected structure
                if len(parts) >= 6 and parts[0] == 'sp':
                    account_id = parts[1]
                    marketplace_id = parts[2]
                    # report_type could theoretically contain '/' if not careful, but based on our upload script it doesn't.
                    # We assume standard length here. If report_type has no '/', length is exactly 6.
                    
                    # More robust parsing:
                    # file_name is parts[-1]
                    # stat_date is parts[-2]
                    # report_type is parts[-3]
                    # marketplace_id is parts[-4]
                    # account_id is parts[-5]
                    # But since we just want the folder, we can join parts[:-1]
                    
                    folder_key = '/'.join(parts[:-1])
                    s3_path = f"s3://{BUCKET_NAME}/{folder_key}"
                    
                    if s3_path not in unique_folders:
                        unique_folders.add(s3_path)
                        
                        file_name = parts[-1]
                        stat_date = parts[-2]
                        report_type = parts[-3]
                        marketplace_id = parts[-4]
                        account_id = parts[-5]
                        
                        results.append({
                            'account_id': account_id,
                            'marketplace_id': marketplace_id,
                            'report_type': report_type,
                            'stat_date': stat_date,
                            's3_path': s3_path
                        })
    except Exception as e:
        print(f"Error accessing S3: {e}")
        return

    output_file = os.path.join(os.path.dirname(__file__), "raw_data_info.csv")
    
    print(f"Found {len(results)} unique folders.")
    print(f"Writing results to {output_file} ...")
    
    with open(output_file, 'w', newline='', encoding='utf-8') as f:
        fieldnames = ['account_id', 'marketplace_id', 'report_type', 'stat_date', 's3_path']
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        
        writer.writeheader()
        for row in results:
            writer.writerow(row)
            
    print("Done!")

if __name__ == "__main__":
    extract_raw_info()
