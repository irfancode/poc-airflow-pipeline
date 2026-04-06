# Airflow Data Pipeline with IaC (POC #3)

Demonstrates data processing with Apache Airflow, Infrastructure as Code, and CI/CD.

## AI vs Manual Components

| Component | AI-Generated | Manually Refined |
|-----------|-------------|-------------------|
| Airflow DAG | ✓ Initial structure | ✓ Added error handling, retries |
| Terraform Airflow infra | ✓ EC2/ECS base | ✓ Security groups, IAM |
| CI pipeline | ✓ Lint/test jobs | ✓ Added deployment |
| Unit tests | ✓ Initial tests | ✓ Added edge cases |

## Directory Structure

```
.
├── dags/
│   ├── etl_pipeline.py      # Main Airflow DAG
│   └── tasks/
│       ├── extract.py       # Data extraction
│       ├── transform.py     # Data transformation
│       └── load.py          # Load to S3
├── infra/terraform/
│   ├── main.tf              # Airflow infrastructure
│   ├── variables.tf
│   └── modules/
│       ├── airflow_ec2/
│       ├── s3/
│       └── iam/
├── ci/
│   ├── .gitlab-ci.yml       # GitLab CI pipeline
│   └── Jenkinsfile          # Jenkins pipeline
└── tests/
    └── test_dag.py          # DAG unit tests
```

## AI Prompts Used

1. **DAG Structure**: "Create Airflow DAG to read CSV from S3, transform data, write back to S3"
2. **Terraform**: "AWS EC2 for Airflow with proper security groups"
3. **IAM**: "IAM role for Airflow to read/write S3"

## Blog Article

This POC supports: **"From CSV to S3: Building an Airflow Data Pipeline with AI-Generated Building Blocks"**
