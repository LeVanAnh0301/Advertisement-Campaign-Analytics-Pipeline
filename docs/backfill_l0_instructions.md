# AWS Glue L0 Backfill Job Instructions

These instructions explain how to deploy and run the AWS Glue job that backfills raw S3 data into the newly created L0 bucket.

## 1. Apply Terraform Changes
First, you need to create the new L0 bucket using Terraform.
1. Navigate to the `terraform` directory:
   ```bash
   cd terraform
   ```
2. Validate and apply the changes:
   ```bash
   terraform plan
   terraform apply
   ```
   (Type `yes` when prompted to create the `ads-analytics-dev-l0` bucket).

## 2. Upload the Configuration File
The Glue job reads the source paths from `raw_data_info.csv`.
1. Upload your local `sample_data/raw_data_info.csv` to the S3 `raw` bucket.
2. The job expects it at the following location:
   `s3://ads-analytics-dev-raw/config/raw_data_info.csv`
   
   Using AWS CLI:
   ```bash
   aws s3 cp sample_data/raw_data_info.csv s3://ads-analytics-dev-raw/config/raw_data_info.csv
   ```

## 3. Create the AWS Glue Job
1. Log into the AWS Management Console and navigate to **AWS Glue**.
2. Go to **ETL jobs** and click **Create job**.
3. Choose **Python Shell** script editor.
4. Name the job `backfill-l0-job`.
5. Under **Job details**:
   - Choose an IAM Role that has **AmazonS3FullAccess** (or specific permissions to read from the raw bucket and write to the l0 bucket).
   - Set "Python version" to 3.
   - Set "Data processing units (DPUs)" to 0.0625 (1/16 DPU) to minimize costs, as this is a lightweight boto3 copy job.
6. In the **Script** tab, copy the contents of `services/glue_jobs/backfill_l0.py` and paste it into the editor.
7. Click **Save**.

## 4. Run the Job
1. Once saved, click **Run** in the top right corner.
2. Go to the **Runs** tab to monitor the execution.
3. Once completed (status = Succeeded), verify the results by navigating to the S3 console and inspecting the `ads-analytics-dev-l0` bucket. You should see the data structured as:
   `L0/amazon/sp/{report_type}/pr_account_id={account_id}/pr_marketplace_id={marketplace_id}/pr_stat_date={stat_date}/{file_name}`
