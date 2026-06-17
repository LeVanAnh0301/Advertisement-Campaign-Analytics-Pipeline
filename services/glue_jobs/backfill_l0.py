import boto3
import csv
import io
import sys

# AWS Glue provides a standard environment where boto3 is available.
# We will use boto3 to copy objects.

SOURCE_BUCKET = "ads-analytics-dev-raw"
DEST_BUCKET = "ads-analytics-dev-l0"
INFO_FILE_KEY = "config/raw_data_info.csv" # Location where raw_data_info.csv is stored in S3

def run_backfill():
    s3_client = boto3.client('s3')
    
    # 1. Download the raw_data_info.csv from S3
    try:
        print(f"Downloading {INFO_FILE_KEY} from {SOURCE_BUCKET}...")
        response = s3_client.get_object(Bucket=SOURCE_BUCKET, Key=INFO_FILE_KEY)
        csv_content = response['Body'].read().decode('utf-8')
    except Exception as e:
        print(f"Error reading CSV file from S3. Please ensure {INFO_FILE_KEY} is uploaded to {SOURCE_BUCKET}.")
        print(e)
        sys.exit(1)
        
    csv_reader = csv.DictReader(io.StringIO(csv_content))
    success_count = 0
    fail_count = 0
    
    # 2. Iterate over the records
    for row in csv_reader:
        account_id = row['account_id']
        marketplace_id = row['marketplace_id']
        report_type = row['report_type']
        stat_date = row['stat_date']
        s3_path = row['s3_path'] # e.g. s3://ads-analytics-dev-raw/sp/ACC11111/...
        
        # Extract folder prefix
        if not s3_path.startswith(f"s3://{SOURCE_BUCKET}/"):
            print(f"Skipping path outside source bucket: {s3_path}")
            continue
            
        prefix = s3_path.replace(f"s3://{SOURCE_BUCKET}/", "")
        if not prefix.endswith('/'):
            prefix += '/'
            
        # 3. List objects in the folder
        try:
            list_resp = s3_client.list_objects_v2(Bucket=SOURCE_BUCKET, Prefix=prefix)
            if 'Contents' not in list_resp:
                print(f"No objects found in {s3_path}")
                continue
                
            for obj in list_resp['Contents']:
                source_key = obj['Key']
                # Skip if it's just the directory itself
                if source_key.endswith('/'):
                    continue
                    
                file_name = source_key.split('/')[-1]
                
                # 4. Construct destination path
                # Formula: L0/amazon/sp/{report_type}/pr_account_id={account_id}/pr_marketplace_id={marketplace_id}/pr_stat_date={stat_date}/{file_name}
                dest_key = f"L0/amazon/sp/{report_type}/pr_account_id={account_id}/pr_marketplace_id={marketplace_id}/pr_stat_date={stat_date}/{file_name}"
                
                # 5. Copy the object
                print(f"Copying {source_key} -> s3://{DEST_BUCKET}/{dest_key}")
                copy_source = {
                    'Bucket': SOURCE_BUCKET,
                    'Key': source_key
                }
                
                s3_client.copy_object(
                    CopySource=copy_source,
                    Bucket=DEST_BUCKET,
                    Key=dest_key
                )
                success_count += 1
                
        except Exception as e:
            print(f"Error processing folder {prefix}: {e}")
            fail_count += 1
            
    print(f"Backfill complete! Successfully copied {success_count} files. Failed: {fail_count}")

if __name__ == "__main__":
    run_backfill()
