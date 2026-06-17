import os
import uuid
import boto3
import random
from datetime import datetime, timedelta

# Bucket name - you can change this to match your actual environment
BUCKET_NAME = "ads-analytics-dev-raw" 

def generate_and_upload_s3_data():
    # Initialize S3 client (ensure you have configured AWS credentials)
    s3_client = boto3.client('s3')
    
    proceed_file = os.path.join(os.path.dirname(__file__), "proceed.txt")
    
    if not os.path.exists(proceed_file):
        print(f"Error: Could not find file {proceed_file}")
        return
        
    with open(proceed_file, 'r') as f:
        lines = f.readlines()
        
    success_count = 0
    for line in lines:
        line = line.strip()
        if not line:
            continue
            
        # Parse data line: {report_type}_{account_id}_{marketplace_id}
        # Since report_type contains "_", we take the last 2 elements as account_id and marketplace_id
        parts = line.split('_')
        if len(parts) < 3:
            print(f"Skipping invalid line: {line}")
            continue
            
        marketplace_id = parts[-1]
        account_id = parts[-2]
        report_type = '_'.join(parts[:-2])
        
        # Generate mock file name
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        unique_id = uuid.uuid4().hex[:6]
        file_name = f"report_{timestamp}_{unique_id}.csv"
        
        # Generate random stat_date
        stat_date = (datetime.now() - timedelta(days=random.randint(0, 30))).strftime("%Y-%m-%d")
        
        # S3 Key structure
        s3_key = f"sp/{account_id}/{marketplace_id}/{report_type}/{stat_date}/{file_name}"
        
        # Create mock data file content
        mock_csv_content = f"id,account_id,marketplace_id,report_type,status\n1,{account_id},{marketplace_id},{report_type},SUCCESS\n"
        
        try:
            print(f"Uploading: s3://{BUCKET_NAME}/{s3_key}")
            s3_client.put_object(
                Bucket=BUCKET_NAME,
                Key=s3_key,
                Body=mock_csv_content.encode('utf-8')
            )
            success_count += 1
        except Exception as e:
            print(f"Upload failed {s3_key}: {e}")
            
    print(f"\nSuccessfully uploaded {success_count}/{len(lines)} files to S3!")

if __name__ == "__main__":
    generate_and_upload_s3_data()
