from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.bash import BashOperator
from airflow.providers.amazon.aws.operators.s3 import S3ListOperator
from airflow.providers.amazon.aws.transfers.local_to_s3 import LocalToS3Operator
from datetime import datetime, timedelta
import pandas as pd
import boto3
import os

default_args = {
    'owner': 'data-team',
    'depends_on_past': False,
    'start_date': datetime(2026, 4, 1),
    'email_on_failure': True,
    'email_on_retry': False,
    'retries': 3,
    'retry_delay': timedelta(minutes=5),
}

dag = DAG(
    'etl_pipeline',
    default_args=default_args,
    description='CSV to S3 ETL pipeline',
    schedule_interval='@daily',
    catchup=False,
    tags=['etl', 'analytics'],
)

S3_BUCKET = os.getenv('S3_BUCKET', 'ai-etl-data')
INPUT_KEY = 'input/raw_data.csv'
OUTPUT_KEY = 'output/processed_data.csv'

def extract_data(**context):
    """Extract data from source."""
    s3_client = boto3.client('s3')
    
    try:
        s3_client.download_file(S3_BUCKET, INPUT_KEY, '/tmp/input.csv')
        return '/tmp/input.csv'
    except Exception as e:
        print(f"Extraction failed: {e}")
        raise

def transform_data(**context):
    """Transform the data."""
    input_file = context['task_instance'].xcom_pull(task_ids='extract')
    output_file = '/tmp/output.csv'
    
    try:
        df = pd.read_csv(input_file)
        
        df = df.dropna()
        
        for col in df.select_dtypes(include=['object']).columns:
            df[col] = df[col].str.strip()
        
        if 'created_at' in df.columns:
            df['created_at'] = pd.to_datetime(df['created_at'])
            
        df['processed_at'] = datetime.now()
        
        df.to_csv(output_file, index=False)
        return output_file
    except Exception as e:
        print(f"Transformation failed: {e}")
        raise

def load_data(**context):
    """Load data to destination."""
    output_file = context['task_instance'].xcom_pull(task_ids='transform')
    
    s3_client = boto3.client('s3')
    
    try:
        s3_client.upload_file(output_file, S3_BUCKET, OUTPUT_KEY)
        print(f"Loaded to s3://{S3_BUCKET}/{OUTPUT_KEY}")
    except Exception as e:
        print(f"Load failed: {e}")
        raise

def validate_data(**context):
    """Validate the processed data."""
    s3_client = boto3.client('s3')
    
    try:
        response = s3_client.get_object(Bucket=S3_BUCKET, Key=OUTPUT_KEY)
        df = pd.read_csv(response['Body'])
        
        print(f"Rows: {len(df)}, Columns: {len(df.columns)}")
        
        if len(df) == 0:
            raise ValueError("Output file is empty")
            
        return True
    except Exception as e:
        print(f"Validation failed: {e}")
        raise

extract = PythonOperator(
    task_id='extract',
    python_callable=extract_data,
    dag=dag,
)

transform = PythonOperator(
    task_id='transform',
    python_callable=transform_data,
    dag=dag,
)

load = PythonOperator(
    task_id='load',
    python_callable=load_data,
    dag=dag,
)

validate = PythonOperator(
    task_id='validate',
    python_callable=validate_data,
    dag=dag,
)

check_bucket = S3ListOperator(
    task_id='check_bucket',
    bucket=S3_BUCKET,
    dag=dag,
)

check_bucket >> extract >> transform >> load >> validate
